import json  # Importa o módulo nativo json para converter entre string JSON e dict/list do Python


def _tratar_string(texto, opcoes):  # Função auxiliar interna para aplicar regras de limpeza em strings
    if not isinstance(texto, str):  # Verifica se `texto` realmente é uma string (`str`)
        return texto  # Se não for string (ex: int, None), devolve sem mexer

    resultado = texto  # Cria uma variável de trabalho com o texto inicial

    if opcoes.get("limpar_pontas", False):  # Checa se a opção "limpar_pontas" está ativa (padrão False)
        resultado = resultado.strip()  # Remove espaços/quebras de linha nas pontas e reatribui a `resultado`

    if "substituir" in opcoes and isinstance(opcoes["substituir"], dict):  # Verifica se há um dict de substituições
        for antigo, novo in opcoes["substituir"].items():  # Percorre cada par (trecho antigo, trecho novo)
            resultado = resultado.replace(antigo, novo)  # Troca todas as ocorrências de `antigo` por `novo`

    if opcoes.get("minusculas", False):  # Verifica se "minusculas" está ativada
        resultado = resultado.lower()  # Converte todo o texto para letras minúsculas
    elif opcoes.get("maiusculas", False):  # Senão, verifica se "maiusculas" está ativada
        resultado = resultado.upper()  # Converte todo o texto para letras maiúsculas

    return resultado  # Retorna a string final tratada


def _tratar_lista(itens, opcoes):  # Função auxiliar interna para tratar listas (`list`)
    if not isinstance(itens, list):  # Garante que `itens` seja uma lista
        return itens  # Se não for lista, devolve o valor original

    resultado = list(itens)  # Cria uma cópia rasa da lista para não mutar a lista original inesperadamente

    opcoes_item = opcoes.get("opcoes_item")  # Busca sub-opções para tratar cada elemento da lista
    if isinstance(opcoes_item, dict):  # Só aplica se `opcoes_item` for um dicionário de regras
        resultado = [_tratar_string(item, opcoes_item) for item in resultado]  # Aplica `_tratar_string` em cada item

    if opcoes.get("remover_vazios", False):  # Verifica se deve remover elementos vazios ou nulos
        resultado = [  # Reconstrói a lista mantendo apenas itens válidos
            item for item in resultado  # Percorre cada item atual de `resultado`
            if item is not None and not (isinstance(item, str) and item.strip() == "")  # Filtra None e strings só com espaços/vazias
        ]

    if opcoes.get("remover_duplicados", False):  # Verifica se deve remover itens repetidos mantendo a ordem
        unicos = []  # Lista auxiliar para guardar elementos únicos
        for item in resultado:  # Percorre cada item da lista atual
            if item not in unicos:  # Só adiciona se ainda não estiver em `unicos`
                unicos.append(item)  # Adiciona o item único ao final de `unicos`
        resultado = unicos  # Substitui `resultado` pela lista sem duplicatas

    if "fatiar" in opcoes and isinstance(opcoes["fatiar"], dict):  # Verifica se há configuração de fatiamento (slice)
        inicio = opcoes["fatiar"].get("inicio")  # Pega índice inicial (pode ser `None` para começar do início)
        fim = opcoes["fatiar"].get("fim")  # Pega índice final (pode ser `None` para ir até o fim)
        resultado = resultado[inicio:fim]  # Fatia a lista usando `inicio:fim`

    return resultado  # Retorna a lista tratada


def _tratar_dict(dados, opcoes):  # Função auxiliar interna para tratar dicionários (`dict`)
    if not isinstance(dados, dict):  # Garante que `dados` seja um dicionário
        return dados  # Se não for dict, devolve sem alterar

    resultado = dict(dados)  # Cria uma cópia do dicionário original para evitar efeitos colaterais diretos

    if opcoes.get("normalizar_chaves", False):  # Verifica se deve padronizar os nomes das chaves
        novas_chaves = {}  # Dicionário temporário com chaves limpas
        for chave, valor in resultado.items():  # Percorre cada par chave/valor do dicionário atual
            chave_limpa = str(chave).strip().replace("_", " ").lower()  # Limpa pontas, troca '_' por espaço e põe em minúsculas
            novas_chaves[chave_limpa] = valor  # Associa o valor original à nova chave normalizada
        resultado = novas_chaves  # Atualiza `resultado` com as chaves normalizadas

    padroes = opcoes.get("padroes")  # Obtém dicionário de valores padrão para chaves ausentes ou `None`
    if isinstance(padroes, dict):  # Verifica se `padroes` é um dicionário válido
        for chave, valor_padrao in padroes.items():  # Percorre cada chave padrão e seu valor default
            if chave not in resultado or resultado[chave] is None:  # Checa se a chave falta ou está `None`
                resultado[chave] = valor_padrao  # Preenche com o valor padrão

    campos = opcoes.get("campos")  # Obtém regras específicas para campos internos do dicionário
    if isinstance(campos, dict):  # Verifica se `campos` é um dicionário válido
        for chave, instrucao_campo in campos.items():  # Percorre cada campo alvo e sua instrução
            if chave in resultado:  # Só processa se a chave existir em `resultado`
                resultado[chave] = aplicar_tratamento(instrucao_campo, resultado[chave])  # Chama recursivamente `aplicar_tratamento` no campo

    return resultado  # Retorna o dicionário tratado


def aplicar_tratamento(instrucoes, dado=None):  # Função principal (ponto de entrada do módulo)
    """  # Início da docstring explicando a função
    Função principal.  # Descrição curta
    Aceita `instrucoes` como `dict` ou `str` (JSON).  # Formatos aceitos em `instrucoes`
    Pode receber `dado` separado ou dentro de instrucoes["dado"].  # Formas de passar o alvo
    """  # Fim da docstring
    if isinstance(instrucoes, str):  # Se `instrucoes` veio como texto JSON
        instrucoes = json.loads(instrucoes)  # Converte a string JSON em dicionário Python

    if not isinstance(instrucoes, dict):  # Valida que após conversão `instrucoes` seja um `dict`
        raise ValueError("instrucoes deve ser um dict ou uma string JSON válida.")  # Lança erro claro se não for válido

    valor = dado if dado is not None else instrucoes.get("dado")  # Escolhe `dado` explícito ou `instrucoes["dado"]`
    opcoes = instrucoes.get("opcoes", instrucoes)  # Usa `instrucoes["opcoes"]` se existir, senão usa o próprio `instrucoes`
    tipo = instrucoes.get("tipo")  # Lê o tipo explícito ("string", "lista", "dict"), se informado

    if tipo == "string" or (tipo is None and isinstance(valor, str)):  # Detecta tratamento de string
        return _tratar_string(valor, opcoes)  # Delega para `_tratar_string`

    if tipo == "lista" or (tipo is None and isinstance(valor, list)):  # Detecta tratamento de lista
        return _tratar_lista(valor, opcoes)  # Delega para `_tratar_lista`

    if tipo == "dict" or (tipo is None and isinstance(valor, dict)):  # Detecta tratamento de dicionário
        return _tratar_dict(valor, opcoes)  # Delega para `_tratar_dict`

    return valor  # Se nenhum tipo conhecido se aplicar, retorna `valor` como está
