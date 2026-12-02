import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from settings import save_settings,load_settings,validate_settings
from brain import enrich


def config():
    return dict(endpoint='http://127.0.0.1:11434/v1/chat/completions',model='existing-model',token_parameter='max_tokens')


class ModelConfigurationTests(unittest.TestCase):
    def test_save_and_load_nonsecret_configuration(self):
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{},clear=True):
            path=Path(folder)/'settings.local.json'
            save_settings(config(),path);self.assertTrue(load_settings(path))
            self.assertEqual(os.environ['IGOR_LLM_MODEL'],'existing-model')
            self.assertNotIn('IGOR_LLM_API_KEY',os.environ)

    def test_key_in_settings_rejected(self):
        data=config();data['api_key']='test-secret'
        with self.assertRaises(ValueError):validate_settings(data)

    def test_explicit_environment_wins(self):
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{'IGOR_LLM_MODEL':'explicit'},clear=True):
            path=Path(folder)/'settings.local.json';save_settings(config(),path);load_settings(path)
            self.assertEqual(os.environ['IGOR_LLM_MODEL'],'explicit')

    def test_remote_plain_http_rejected(self):
        data=config();data['endpoint']='http://example.com/v1/chat/completions'
        with self.assertRaises(ValueError):validate_settings(data)

    def test_ollama_uses_supported_token_parameter(self):
        captured=[]
        def response(body):
            captured.append(body)
            return {'choices':[{'finish_reason':'stop','message':{'content':'{"candidates":[]}'}}]}
        with patch.dict(os.environ,{'IGOR_LLM_ENDPOINT':config()['endpoint'],'IGOR_LLM_MODEL':'existing-model','IGOR_LLM_TOKEN_PARAMETER':'max_tokens'},clear=True):
            result=enrich(dict(candidates=[],primary_headlines=[],global_context={}),request_fn=response)
        self.assertEqual(result['brain'],'configured_llm')
        self.assertEqual(captured[0]['max_tokens'],4000)
        self.assertNotIn('max_completion_tokens',captured[0])

    def test_missing_settings_does_not_invent_model(self):
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{},clear=True):
            self.assertFalse(load_settings(Path(folder)/'missing.json'))
            self.assertNotIn('IGOR_LLM_MODEL',os.environ)
