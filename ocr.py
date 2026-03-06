import re
from paddleocr import PaddleOCR

ocr = PaddleOCR(lang="pt")

result = ocr.predict("test.jpg")

cpf_encontrado = None
cpf = ''

for res in result:
    textos = res['rec_texts']   # textos reconhecidos
    for texto in textos:
        # CPF
        match = re.search(r'\d{3}\.\d{3}\.\d{3}-\d{2}', texto)
        if match:
            cpf_encontrado = match.group()
            break

        #
        match = re.search(r'\d{11}', texto)
        if match:
            cpf = match.group()
            cpf_encontrado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
            break

        #
        match = re.search(r'\d{9}/\d{2}', texto)
        if match:
            cpf = match.group()
            cpf_encontrado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}{cpf[9:]}"
            break
        
        #
        match = re.search(r'\d{9}-\d{2}', texto)
        if match:
            cpf = match.group()
            cpf_encontrado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}{cpf[9:]}"
            break
    
        #
        match = re.search(r'\d{9} \d{2}', texto)
        if match:
            cpf = match.group()
            cpf_encontrado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}{cpf[9:]}"
            break
        

        match = re.search(r'\d{2}/\d{2}/\d{4}', texto)
        if match:
            data_encontrada = match.group()
            print("Data encontrada:", data_encontrada)
print(cpf)

if cpf_encontrado:
    print("CPF encontrado:", cpf_encontrado)
else:
    print("CPF não encontrado")