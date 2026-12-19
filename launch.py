"""Start Relay on loopback. Read API credentials from the Windows user vault."""
import os
import sys
import socket
import threading
import webbrowser

import httpx
import uvicorn

CLOUD = 'https://api.hindsight.ai'
BANK = 'relay-demo'


def check(token):
    if not token or not token.isascii() or any(c.isspace() for c in token):
        return 'Paste only your Cloud API key, without spaces.'
    try:
        with httpx.Client(headers={'Authorization': 'Bearer ' + token}, timeout=12) as client:
            url = CLOUD + '/v1/default/banks/' + BANK
            def probe():
                # The legacy GET on the bank root was removed. PUT still creates banks.
                response = client.get(url + '/config')
                if response.status_code in (403, 405):
                    response = client.get(url + '/stats')
                return response
            r = probe()
            if r.status_code == 404:
                r = client.put(url, json={'name': 'Relay demo'})
                if r.is_success:
                    r = probe()
            if r.is_success and isinstance(r.json(), dict):
                return ''
            return {
                401: 'Key rejected. Paste a current Hindsight Cloud key.',
                402: 'Check your Hindsight Cloud credits.',
                403: 'Grant this Cloud key access to the relay-demo bank.',
                404: 'Create a memory bank with ID relay-demo in Cloud, then retry.',
                429: 'Rate limit reached. Wait a minute and retry.'
            }.get(r.status_code, f'{r.request.method} {r.request.url.path} returned HTTP {r.status_code}.')
    except (httpx.HTTPError, ValueError):
        return 'Cannot reach Hindsight Cloud. Check internet access or use the offline demo.'


class Credentials:
    service = 'Relay Incident Intelligence'
    names = ('HINDSIGHT_API_KEY', 'RELAY_CHAT_KEY')

    def __init__(self, vault):
        self.vault = vault

    def load(self):
        cloud, chat = (self.vault.get_password(self.service, name) for name in self.names)
        return [cloud or os.getenv('HINDSIGHT_API_KEY', '').strip(),
                chat or self.vault.get_password(self.service, 'XAI_API_KEY')
                or os.getenv('GROQ_API_KEY', '').strip() or os.getenv('XAI_API_KEY', '').strip()]

    def resolve(self, values, offline):
        if offline:
            return ['', '']
        return [value or saved for value, saved in zip(values, self.load())]

    def remember(self, values):
        for name, value in zip(self.names, values):
            if value:
                self.vault.set_password(self.service, name, value)

    def forget(self):
        for name in (*self.names, 'XAI_API_KEY'):
            if self.vault.get_password(self.service, name):
                self.vault.delete_password(self.service, name)


def start():
    import tkinter as tk
    from tkinter import messagebox
    from queue import SimpleQueue
    import server
    from keyring.backends.Windows import WinVaultKeyring

    vault = WinVaultKeyring()
    keys = Credentials(vault)
    root = tk.Tk()
    root.title('Relay  •  Connections')
    root.configure(bg='#101427', padx=26, pady=22)
    root.resizable(False, False)

    def label(text, size=10):
        item = tk.Label(root, text=text, fg='#dedafa', bg='#101427', font=('Segoe UI', size),
                        justify='left', wraplength=420)
        item.pack(anchor='w', pady=4)
        return item

    label('Relay   /   Private workspace', 17)
    label('Keys stay in Windows Credential Manager for your account.\nLeave a field blank to keep its saved value.')
    boxes = []
    for title in ('Hindsight Cloud  •  relay-demo', 'AI chat  •  Groq or xAI (Grok)'):
        label(title)
        field = tk.Entry(root, show='*', width=45, font=('Segoe UI', 12))
        field.pack(pady=(0, 8))
        boxes.append(field)
    status = label('Enter one or both keys once, or open the offline demo.')
    controls = tk.Frame(root, bg='#101427')
    controls.pack(fill='x', pady=10)
    events = SimpleQueue()
    worker = None
    address = None

    def forget():
        if not messagebox.askyesno('Forget keys', 'Remove both saved Relay credentials from this Windows account?'):
            return
        try:
            keys.forget()
            for box in boxes:
                box.delete(0, 'end')
            status.config(text='Saved keys removed. Environment settings are unchanged.')
        except Exception:
            status.config(text='Check Windows Credential Manager to remove the keys.')

    def work(values, offline):
        nonlocal worker
        try:
            tokens = keys.resolve(values, offline)
            cloud, chat = tokens
            if not offline and not any(tokens):
                return events.put(('error', 'Enter a Cloud or chat key, or choose Offline.'))
            if any(t and (not t.isascii() or not t.isprintable() or ' ' in t) for t in tokens):
                return events.put(('error', 'Use keys without spaces or line breaks.'))
            if (chat and not server.provider(chat)) or (cloud and not cloud.startswith('hsk_')):
                return events.put(('error', 'Use a Hindsight Cloud key above and a Groq or xAI key below.'))
            error = check(cloud) if cloud else ''
            if error:
                return events.put(('error', error))
            with socket.socket() as listener:
                try:
                    listener.bind(('127.0.0.1', 8000))
                except OSError:
                    listener.bind(('127.0.0.1', 0))
                if not offline:
                    keys.remember(values)
                server.url, server.key, server.bank = CLOUD if cloud else '', cloud, BANK
                server.checked, server.chat_key = bool(cloud), chat
                port = listener.getsockname()[1]
                worker = uvicorn.Server(uvicorn.Config(server.app, host='127.0.0.1', port=port,
                                                       log_config=None, access_log=False))
                events.put(('starting', f'http://127.0.0.1:{port}'))
                worker.run(sockets=[listener])
                events.put(('stopped', ''))
        except BaseException:
            events.put(('error', 'Could not start Relay. Check Windows credentials and the installed dependencies.'))

    def poll():
        nonlocal address
        while not events.empty():
            event, value = events.get()
            if event == 'error':
                for b in controls.winfo_children():
                    b.config(state='normal')
                status.config(text=value)
                return
            if event == 'stopped':
                root.destroy()
                return
            address = value
        if address and worker.started:
            for box in boxes:
                box.delete(0, 'end')
                box.config(state='disabled')
            status.config(text=address + '\nRunning locally. Stop Relay before changing keys.')
            for b in controls.winfo_children():
                b.destroy()
            tk.Button(controls, text='Open dashboard', command=lambda: webbrowser.open(address)).pack(side='left')
            tk.Button(controls, text='Stop Relay', command=stop).pack(side='right')
            webbrowser.open(address)
            root.iconify()
            return
        root.after(100, poll)

    def stop():
        if worker:
            worker.should_exit = True
        root.destroy()

    def connect(offline=False):
        for b in controls.winfo_children():
            b.config(state='disabled')
        status.config(text='Starting Relay…')
        threading.Thread(target=work, args=([box.get().strip() for box in boxes], offline), daemon=True).start()
        root.after(100, poll)

    root.protocol('WM_DELETE_WINDOW', stop)
    for caption, command in [('Save & open', connect), ('Offline', lambda: connect(True)), ('Forget keys', forget)]:
        tk.Button(controls, text=caption, command=command, padx=9).pack(side='left', padx=4)
    try:
        if any(keys.load()):
            status.config(text='Saved keys found. Use Save & open to keep or replace them.')
            if '--settings' not in sys.argv:
                root.after_idle(connect)
    except Exception:
        status.config(text='Windows Credential Manager unavailable. Offline mode is available.')
    root.mainloop()


if __name__ == '__main__':
    try:
        start()
    except Exception:
        from tkinter import messagebox
        messagebox.showerror('Relay', 'Could not start. Extract the complete ZIP and use Open Relay.pyw.')
