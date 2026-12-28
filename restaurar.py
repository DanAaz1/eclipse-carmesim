"""Reúne as partes dos dois arquivos grandes desta branch, com conferência SHA-256."""
from pathlib import Path
from hashlib import sha256
from sys import exit
base=Path(__file__).resolve().parent
itens=[('Eclipse.blend', ['Eclipse.blend.001', 'Eclipse.blend.002'], '85c171d3ed64409cc3d206cea345f6d8492af1cc34ed11ce7c0ba4673bf115f4'), ('Eclipse-Windows.zip', ['Eclipse-Windows.zip.001', 'Eclipse-Windows.zip.002', 'Eclipse-Windows.zip.003'], '2976dd00a9b870835a38339e39c67582249b39a9fd298406dda4008f2a4d481a')]
for nome,partes,resumo in itens:
    destino=base/nome
    if destino.exists():
        if sha256(destino.read_bytes()).hexdigest()!=resumo:
            exit(f"Já existe uma cópia diferente de {nome}. Guarde-a em outro local antes de continuar.")
        print(f"{nome} já está íntegro.")
        continue
    dados=b"".join((base/n).read_bytes() for n in partes)
    if sha256(dados).hexdigest()!=resumo:
        exit(f"Partes incompletas ou danificadas de {nome}.")
    with destino.open("xb") as arquivo:
        arquivo.write(dados)
    print(f"{nome} restaurado e verificado.")
