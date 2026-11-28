# ImageLab — Comparador de Imagens

Projeto acadêmico de Computação Gráfica que compara duas imagens estáticas, identifica diferenças visuais e apresenta métricas e visualizações usando Python e OpenCV.

## 1. Objetivo

Receber uma imagem de referência e uma imagem para comparação. O sistema padroniza as dimensões, analisa a similaridade estrutural e destaca regiões com diferenças de intensidade.

## 2. Funcionalidades

- Seleção de duas imagens locais (PNG, JPG, JPEG, BMP, TIF e TIFF).
- Validação de arquivos e mensagens de erro.
- Redimensionamento da segunda imagem para as dimensões da primeira.
- Conversão para escala de cinza e filtro Gaussiano configurável.
- Comparação estrutural por SSIM.
- Diferença absoluta, limiarização e operações morfológicas opcionais.
- Sobreposição das regiões diferentes em vermelho e contornos em amarelo.
- Mapa de calor da intensidade das diferenças.
- Máscara binária das regiões classificadas como diferentes.
- Métricas SSIM, área diferente, MSE, tempo e quantidade de contornos.
- Exportação da sobreposição em imagem e de relatório TXT.

## 3. Requisitos

- Windows, Linux ou macOS.
- Python 3.10 ou superior (Python 3.12 recomendado).
- Dependências listadas em `requirements.txt`.

## 4. Instalação e execução (Windows)

Abra o terminal do VS Code na pasta do projeto e execute:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Também é possível executar `EXECUTAR.bat` depois de instalar as dependências. Se o comando `py -3.12` não existir, instale o Python 3.12 ou crie o ambiente virtual com uma versão compatível já instalada.

## 5. Como utilizar

1. Clique em **Imagem 1** e selecione a imagem de referência.
2. Clique em **Imagem 2** e selecione a imagem a comparar.
3. Ajuste o limiar de diferença (0 a 100).
4. Escolha o kernel Gaussiano (1, 3, 5, 7 ou 9). O valor 1 desativa a suavização.
5. Ative ou desative a limpeza morfológica.
6. Clique em **Comparar agora**.
7. Analise a sobreposição, o mapa de calor, a máscara e as métricas.
8. Use **Salvar imagem** ou **Exportar relatório** para guardar o resultado.

## 6. Pipeline de processamento

1. **Aquisição e validação:** leitura das duas imagens e verificação do formato.
2. **Redimensionamento:** ajuste da imagem B às dimensões da imagem A para permitir comparação pixel a pixel.
3. **Escala de cinza:** conversão BGR para tons de cinza.
4. **Suavização Gaussiana:** redução de ruídos e pequenas variações locais.
5. **SSIM:** cálculo da similaridade estrutural por luminância, contraste e estrutura.
6. **Diferença absoluta:** cálculo da variação de intensidade entre pixels.
7. **Limiarização:** criação de uma máscara binária conforme a sensibilidade escolhida.
8. **Morfologia:** abertura e fechamento opcionais para reduzir pontos isolados e preencher pequenas falhas.
9. **Representação:** sobreposição colorida, contornos, mapa de calor e máscara.
10. **Avaliação:** cálculo das métricas e tempo de processamento.

## 7. Métricas

- **SSIM (%):** similaridade estrutural; quanto mais próximo de 100%, maior a semelhança estrutural.
- **Área diferente (%):** proporção de pixels classificados como diferentes após limiarização e morfologia.
- **MSE:** erro quadrático médio entre as intensidades em escala de cinza; quanto menor, menor o erro médio.
- **Tempo (ms):** duração da análise.
- **Contornos:** quantidade de regiões externas detectadas na máscara.

O SSIM é calculado sobre as imagens em escala de cinza, antes do filtro Gaussiano configurável. A área diferente depende do limiar, do filtro e da limpeza morfológica. Essas medidas não identificam o significado dos objetos.

## 8. Testes automatizados

Execute:

```powershell
python -m unittest discover -s tests -v
```

Os testes cobrem imagens idênticas, uma região modificada, geração das visualizações, kernel inválido, limiar inválido e imagem vazia. Os resultados devem ser executados no computador usado para a apresentação e registrados pela equipe.

## 9. Estrutura de pastas

```text
Comparador_Imagens_Projeto/
├── app.py
├── requirements.txt
├── README.md
├── EXECUTAR.bat
├── src/
│   ├── __init__.py
│   └── comparison.py
├── tests/
│   └── test_comparison.py
├── data/
│   └── testes/
│       ├── 1.png
│       └── 2.png
└── docs/
    ├── relatorio_tecnico.md
```

## 10. Limitações e cuidados

- Mudanças de iluminação, rotação, perspectiva, deslocamento e enquadramento podem gerar diferenças.
- O redimensionamento direto pode alterar a proporção da imagem B.
- O sistema não realiza alinhamento automático nem reconhecimento semântico.
- SSIM e MSE devem ser interpretados em conjunto com a máscara e o mapa de calor.
- Utilize imagens próprias, sintéticas ou com autorização de uso.

## 11. Tecnologias e créditos

- Python: linguagem principal.
- OpenCV: leitura, processamento, morfologia, mapas de calor e composição visual.
- NumPy: operações matriciais.
- Pillow: exibição das imagens na interface Tkinter.
- As imagens da pasta `testes` acompanham o projeto para demonstração.
- O ChatGPT foi utilizado como apoio à programação, depuração e documentação. A equipe deve revisar o código, executar os testes, compreender as etapas e declarar esse apoio conforme as regras da disciplina.

## 12. Identificação da equipe

Integrantes: PABLO FERNANDES DE SOUZA, PEDRO DOUGLAS GONCALVES QUEIROZ, LUIS FELIPE ROMAO DE OLIVEIRA E LUCAS OLIVEIRA ALVES 
Turma: 6º período de Engenharia de Computação.  
Professor: Pedro Cândido.  
Disciplina: Computação Gráfica.

## Declaração de uso de Inteligência Artificial

Durante o desenvolvimento do projeto ImageLab – Comparador de Imagens, foi utilizada a ferramenta ChatGPT, desenvolvida pela OpenAI, como apoio em algumas etapas do trabalho.

A ferramenta foi utilizada para auxiliar na elaboração e correção de trechos de código Python, identificação e resolução de erros, melhorias na interface gráfica, organização da documentação e esclarecimento de conceitos relacionados à visão computacional e ao processamento de imagens.

As sugestões fornecidas pela ferramenta foram analisadas e revisadas durante o desenvolvimento. O projeto foi executado e testado pelo estudante, que permanece responsável pelo código, pelas decisões tomadas e pelo resultado final apresentado.

A inteligência artificial foi utilizada como ferramenta de apoio, não como substituta do aprendizado e da participação do estudante no desenvolvimento do projeto.
