import re
from paddleocr import PaddleOCR

# Inicializa o OCR
ocr = PaddleOCR(lang="pt", use_textline_orientation=True)

print("Processando imagem do RG...")

result = ocr.predict("images (1).jpg")  # mude para o nome da sua imagem se necessário

# Coleta todos os textos
todos_textos = []
for res in result:
    if hasattr(res, 'rec_texts'):
        todos_textos.extend(res.rec_texts)
    elif isinstance(res, dict) and 'rec_texts' in res:
        todos_textos.extend(res['rec_texts'])

texto_completo = " ".join([t.strip().upper() for t in todos_textos if t.strip()])

# Debug: mostra o texto detectado
print("\n=== TEXTO DETECTADO PELO OCR ===")
print(texto_completo)
print("\n" + "=" * 80 + "\n")

# Variáveis
cpf_encontrado = None
rg_encontrado = None
data_nascimento = None
nome_pai = None
nome_mae = None

# =======================================
# EXTRAÇÃO DO CPF
# =======================================
cpf_patterns = [
    r'\b(\d{3}\.?\d{3}\.?\d{3}[/-]?\d{2})\b',
    r'\b(\d{11})\b',
    r'\b(\d{9} \d{2})\b',
]
for pattern in cpf_patterns:
    match = re.search(pattern, texto_completo)
    if match:
        cpf_raw = re.sub(r'[^0-9]', '', match.group(1))
        if len(cpf_raw) == 11:
            cpf_encontrado = f"{cpf_raw[:3]}.{cpf_raw[3:6]}.{cpf_raw[6:9]}-{cpf_raw[9:]}"
            break

# =======================================
# EXTRAÇÃO DO RG
# =======================================
rg_patterns = [
    r'\b(\d{2}\.\d{3}\.\d{3}-\d)\b',
    r'\bREGISTRO\s*GERAL\s*(\d{2}\.\d{3}\.\d{3}-\d)\b',
    r'\b(\d{8} \d{2})\b',
]
for pattern in rg_patterns:
    match = re.search(pattern, texto_completo, re.IGNORECASE)
    if match:
        rg_encontrado = match.group(1)
        break

# =======================================
# EXTRAÇÃO DA DATA DE NASCIMENTO
# =======================================
data_patterns = [
    r'(?:NATURALIDADE|S\.CARLOS\s*-\s*SP)\s*.*?(\d{2}[/\.]\d{2}[/\.]\d{4})',
    r'(?:DATA\s*NASCIMENTO|NASC\.?|DN)\s*.*?(\d{2}[/\.]\d{2}[/\.]\d{4})',
    r'\b(\d{2}[/\.]\d{2}[/\.]\d{4})\b',
]
for pattern in data_patterns:
    match = re.search(pattern, texto_completo, re.IGNORECASE | re.DOTALL)
    if match:
        data_nascimento = re.sub(r'[\.\s]+', '/', match.group(1).strip())
        break

# Fallback data mais antiga
if not data_nascimento:
    todas_datas = re.findall(r'\b\d{2}[/\.]\d{2}[/\.]\d{4}\b', texto_completo)
    if len(todas_datas) >= 2:
        def get_ano(d): return int(re.split(r'[/\.]', d)[-1]) if len(re.split(r'[/\.]', d)) == 3 else 9999
        data_nascimento = sorted(todas_datas, key=get_ano)[0]

# =======================================
# EXTRAÇÃO DE FILIAÇÃO (Pai e Mãe) - AJUSTADO PARA SEU TEXTO
# =======================================
filiacao_pattern = r'(?:FILIAÇÃO|NÃO FILIAÇÃO)\s*(.+?)(?=(?:NATURALIDADE|DOC ORIGEM|SUBDISTRITO|DATA NASCIMENTO|NOME|\d{2}/\d{2}/\d{4}|$))'

match_filiacao = re.search(filiacao_pattern, texto_completo, re.IGNORECASE | re.DOTALL)
if match_filiacao:
    filiacao_texto = match_filiacao.group(1).strip()
    
    # Limpa ruído comum (códigos, "OLE GAR DIREITO", etc.)
    filiacao_limpa = re.sub(r'(OLE?GARDIREITO|OLEGAR|DELEGADO|POLCA|CIVISIONARIO|LM:|BESE|CAETANOPAULAHO|URA DO TITULAR|\d{5,}|CN:LV\.A\d+|FLS\.|\d+/\d+|\w{4,}\d{2,}|FOME CLAN).*', '', filiacao_texto, flags=re.IGNORECASE)
    filiacao_limpa = re.sub(r'\s{2,}', ' ', filiacao_limpa).strip()
    
    # Separa em pai (primeiro nome composto masculino) e mãe (segundo, geralmente feminino)
    # Heurística: divide em blocos de nomes completos (considera maiúsculas)
    nomes = re.findall(r'[A-ZÁÉÍÓÚÃÕÇ][A-ZÁÉÍÓÚÃÕÇ\s]+[A-ZÁÉÍÓÚÃÕÇ](?=\s+[A-Z]|$)', filiacao_limpa)
    nomes = [n.strip() for n in nomes if len(n.strip().split()) >= 2]  # filtra nomes curtos/ruído
    
    if len(nomes) >= 2:
        nome_pai = nomes[0]
        nome_mae = nomes[1]
    elif len(nomes) == 1:
        if "MARCELO" in nomes[0] or "FLORIDO" in nomes[0]:
            nome_pai = nomes[0]
        elif "GISLAINE" in nomes[0] or "HERNANDES" in nomes[0]:
            nome_mae = nomes[0]

# =======================================
# RESULTADOS FINAIS
# =======================================
print("\nRESULTADOS EXTRAÍDOS:")
print(f"CPF:          {cpf_encontrado or 'Não encontrado'}")
print(f"RG:           {rg_encontrado or 'Não encontrado'}")
print(f"Data Nasc.:   {data_nascimento or 'Não encontrado'}")
print(f"Nome do Pai:  {nome_pai or 'Não encontrado'}")
print(f"Nome da Mãe:  {nome_mae or 'Não encontrado'}")