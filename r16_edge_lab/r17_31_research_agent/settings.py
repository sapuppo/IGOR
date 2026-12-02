"""Non-secret local model settings. API tokens remain environment-only."""
import json
import os
from pathlib import Path
import urllib.parse

DEFAULT_PATH=Path(__file__).parent/'settings.local.json'


def validate_settings(data):
    if not isinstance(data,dict) or set(data)!={'endpoint','model','token_parameter'}:
        raise ValueError('settings must contain endpoint, model and token_parameter only; no keys')
    endpoint=data['endpoint'];model=data['model']
    if not isinstance(endpoint,str) or not isinstance(model,str) or not model.strip() or len(model)>200:
        raise ValueError('invalid endpoint or model')
    parsed=urllib.parse.urlparse(endpoint)
    if parsed.username or parsed.password or parsed.query or parsed.fragment or not parsed.hostname:
        raise ValueError('invalid endpoint; credentials are not allowed in the URL')
    if parsed.scheme!='https' and not (parsed.scheme=='http' and parsed.hostname in ('localhost','127.0.0.1','::1')):
        raise ValueError('remote endpoint requires HTTPS')
    if not parsed.path.endswith('/chat/completions'):
        raise ValueError('use the full Chat Completions endpoint URL')
    if data['token_parameter'] not in ('max_tokens','max_completion_tokens'):
        raise ValueError('unsupported token parameter')
    return data


def load_settings(path=DEFAULT_PATH):
    path=Path(path)
    if not path.exists():
        return False
    data=validate_settings(json.loads(path.read_text(encoding='utf-8')))
    for field,key in (('endpoint','IGOR_LLM_ENDPOINT'),('model','IGOR_LLM_MODEL'),('token_parameter','IGOR_LLM_TOKEN_PARAMETER')):
        os.environ.setdefault(key,data[field])
    return True


def save_settings(data,path=DEFAULT_PATH):
    data=validate_settings(data)
    path=Path(path)
    temp=path.with_suffix('.tmp')
    fd=os.open(temp,os.O_CREAT|os.O_WRONLY|os.O_TRUNC,0o600)
    with os.fdopen(fd,'w',encoding='utf-8') as stream:
        json.dump(data,stream,indent=2)
    temp.replace(path)
