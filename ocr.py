import re
from paddleocr import PaddleOCR

ocr = PaddleOCR(lang="pt")

result = ocr.predict("images (1).jpg")

cpf_encontrado = None
cpf = ''

for res in result:
    textos = res['rec_texts']   # textos reconhecidos
    for texto in textos:
        # procura CPF formatado
        match = re.search(r'\d{3}\.\d{3}\.\d{3}-\d{2}', texto)
        if match:
            cpf_encontrado = match.group()
            break

        # procura CPF sem máscara
        match = re.search(r'\d{11}', texto)
        if match:
            cpf = match.group()
            cpf_encontrado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
            break

        # procura CPF new máscara
        match = re.search(r'\d{9}/\d{2}', texto)
        if match:
            cpf = match.group()
            cpf_encontrado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}{cpf[9:]}"
            break
        
        # procura CPF new máscara
        match = re.search(r'\d{9}-\d{2}', texto)
        if match:
            cpf = match.group()
            cpf_encontrado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}{cpf[9:]}"
            break
    
        # procura CPF new máscara
        match = re.search(r'\d{9} \d{2}', texto)
        if match:
            cpf = match.group()
            cpf_encontrado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}{cpf[9:]}"
            break
        
print(cpf)

if cpf_encontrado:
    print("CPF encontrado:", cpf_encontrado)
else:
    print("CPF não encontrado")