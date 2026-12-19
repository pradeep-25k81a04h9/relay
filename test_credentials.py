"""Run without a real Windows vault or provider keys."""
import os
from unittest.mock import patch

from launch import Credentials


class Vault:
    def __init__(self):
        self.values = {}

    def get_password(self, service, name):
        return self.values.get((service, name))

    def set_password(self, service, name, value):
        self.values[service, name] = value

    def delete_password(self, service, name):
        del self.values[service, name]


with patch.dict(os.environ, {}, clear=True):
    vault = Vault()
    first = Credentials(vault)
    blank = ['', '']
    assert first.load() == blank
    first.remember(['dummy-cloud', 'dummy-chat'])
    second = Credentials(vault)
    assert second.resolve(blank, False) == ['dummy-cloud', 'dummy-chat']
    assert second.resolve(blank, True) == blank
    second.remember(['', 'replacement'])
    assert second.load() == ['dummy-cloud', 'replacement']
    second.forget()
    assert second.load() == blank
    os.environ['XAI_API_KEY'] = 'dummy-fallback'
    assert second.load() == ['', 'dummy-fallback']
    assert not vault.values
print('Credential reuse, offline, replacement and removal checks passed')

with patch.dict(os.environ, {'GROQ_API_KEY': 'gsk_dummy'}, clear=True):
    keys = Credentials(Vault())
    assert keys.load() == ['', 'gsk_dummy']
    keys.vault.set_password(keys.service, 'XAI_API_KEY', 'xai-old')
    assert keys.load()[1] == 'xai-old'
    keys.remember(['', 'gsk_new'])
    assert keys.load()[1] == 'gsk_new'
    keys.forget()
    assert not keys.vault.values
