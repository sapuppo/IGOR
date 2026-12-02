"""Interactive model setup. Never saves API tokens or downloads models."""
import argparse
import json
import urllib.request
from brain import NoRedirect, enrich
from settings import DEFAULT_PATH, save_settings, load_settings


def installed_models(base='http://127.0.0.1:11434'):
    with urllib.request.build_opener(NoRedirect).open(base+'/api/tags',timeout=10) as stream:
        raw=stream.read(1000001)
    if len(raw)>1000000:
        raise ValueError('model listing too large')
    return sorted({m['name'] for m in json.loads(raw)['models'] if isinstance(m.get('name'),str)})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local',action='store_true',help='detect already installed Ollama models')
    parser.add_argument('--check',action='store_true',help='test configured model with a tiny JSON research request')
    args=parser.parse_args()
    try:
        if args.check:
            load_settings()
            # Uses the exact production JSON parser/validation, not a port-only test.
            sample=dict(candidates=[],primary_headlines=[],global_context={},mode='configuration_probe')
            answer=enrich(sample)
            if answer['brain']!='configured_llm':
                raise ValueError('model response not validated')
            print('IA respondeu e o JSON passou na validacao. Nenhuma ordem foi enviada.')
            return 0
        if args.local:
            models=installed_models()
            if not models:
                print('Ollama acessivel, mas nenhum modelo instalado. Nenhum download foi iniciado.')
                return 2
            for i,name in enumerate(models,1):
                print(f'{i}. {name}')
            selected=int(input('Numero do modelo: '))-1
            if not 0<=selected<len(models):
                raise ValueError('invalid model selection')
            data=dict(endpoint='http://127.0.0.1:11434/v1/chat/completions',model=models[selected],token_parameter='max_tokens')
        else:
            print('Configuracao de API. Nao cole chaves aqui; use IGOR_LLM_API_KEY no ambiente local.')
            endpoint=input('URL completa de Chat Completions: ').strip()
            model=input('Nome exato do modelo: ').strip()
            token=input('Parametro de limite [max_completion_tokens / max_tokens]: ').strip() or 'max_completion_tokens'
            data=dict(endpoint=endpoint,model=model,token_parameter=token)
        save_settings(data)
        print('Configuracao salva sem credenciais. Execute configure_model.py --check para testar.')
        return 0
    except (OSError,ValueError,KeyError,TypeError,IndexError):
        print('Configuracao/teste nao concluido. Verifique servidor, modelo e credencial local; nenhuma chave foi exibida.')
        return 2


if __name__=='__main__':
    raise SystemExit(main())
