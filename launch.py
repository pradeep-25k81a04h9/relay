"""Start Relay on loopback. Cloud secrets stay in this Python process."""
import getpass
import os
import socket
import threading
import time
import webbrowser

import httpx
import uvicorn

CLOUD = 'https://api.hindsight.ai'
BANK = 'relay-demo'


def check(token):
    if not token.isascii() or any(c.isspace() for c in token):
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


def prompt():
    try:
        import tkinter as tk
        root = tk.Tk()
    except Exception:
        while True:
            token = getpass.getpass('Cloud API key (hidden), or Enter for offline demo: ').strip()
            error = check(token) if token else ''
            if not error:
                return token
            print(error)
    root.title('Relay 2.0 | Incident intelligence')
    root.resizable(False, False)
    frame = tk.Frame(root, padx=25, pady=20)
    frame.pack()
    tk.Label(frame, text='Connect Hindsight Cloud', font=('Segoe UI', 16, 'bold')).pack(anchor='w')
    tk.Label(frame, text='Paste a Cloud key below. It stays in memory until you close Relay.').pack(anchor='w')
    entry = tk.Entry(frame, show='*', width=54, font=('Consolas', 11))
    entry.pack(pady=12)
    entry.focus_set()
    msg = tk.StringVar(value='Connect checks access and creates relay-demo if missing.')
    tk.Label(frame, textvariable=msg, wraplength=420, fg='#00675f').pack()
    result = []
    def connect(event=None):
        token = entry.get().strip()
        if not token:
            msg.set('Paste a Cloud key or choose Offline demo.')
            return
        msg.set('Checking relay-demo on api.hindsight.ai ...')
        root.update_idletasks()
        error = check(token)
        if error:
            msg.set(error)
            return
        result.append(token)
        root.destroy()
    def offline():
        result.append('')
        root.destroy()
    root.bind('<Return>', connect)
    tk.Button(frame, text='Connect', command=connect, bg='#00796f', fg='white', width=18).pack(side='right', pady=12)
    tk.Button(frame, text='Offline demo', command=offline, width=18).pack(side='left', pady=12)
    root.mainloop()
    return result[0] if result else None


def start():
    import server
    with socket.socket() as listener:
        try:
            listener.bind(('127.0.0.1', 8000))
        except OSError:
            listener.bind(('127.0.0.1', 0))
        port = listener.getsockname()[1]
        token = prompt()
        if token is None:
            return
        server.url = CLOUD if token else ''
        server.key = token
        server.bank = BANK
        server.checked = bool(token)
        app = uvicorn.Server(uvicorn.Config(server.app, host='127.0.0.1', port=port))
        def open_browser():
            for _ in range(200):
                if app.started:
                    webbrowser.open(f'http://127.0.0.1:{port}')
                    return
                time.sleep(.1)
        threading.Thread(target=open_browser, daemon=True).start()
        app.run(sockets=[listener])


if __name__ == '__main__':
    start()
