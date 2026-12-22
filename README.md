# Pergunte ao Código do Consumidor

Pergunte em português do dia a dia e receba uma resposta em linguagem simples, com os artigos da
Lei 8.078/1990 ao lado para conferir.

## Como funciona

1. A lei, publicada pelo Planalto, é separada por artigo.
2. A página envia a lei inteira ao Gemini junto com a pergunta.
3. Citação de artigo que não existe é descartada, e sem citação válida o sistema diz que não sabe.

Também construí uma busca híbrida (significado com pgvector + palavras com a busca em português do
PostgreSQL). Ela foi medida contra o envio da lei inteira, que acertou mais, e por isso a página
usa a lei inteira. A busca continua disponível pela linha de comando.

## Medindo a busca

Com 25 perguntas cujo artigo esperado está em [`avaliacao/gabarito.csv`](avaliacao/gabarito.csv),
o artigo certo aparece entre os cinco primeiros em:

| Busca | Acertos |
|---|---|
| Primeira versão (só significado, modelo menor) | 17/25 |
| Modelo menor + palavras | 18/25 |
| Modelo maior, só significado | 19/25 |
| Modelo maior + palavras (adotada) | 21/25 |

É um gabarito pequeno e escrito para este projeto, então os números comparam versões entre si e
não garantem o acerto em qualquer pergunta.

## Só a busca ou a lei inteira?

A lei é pequena o bastante para ir inteira no pedido à IA, então as duas formas foram medidas nas
mesmas 30 perguntas com o `gemini-3.5-flash-lite` (25 sobre a lei e 5 fora dela):

| O que a IA recebe | Citou um artigo esperado | Recusou o que está fora da lei |
|---|---|---|
| Os 8 artigos da busca | 20/25 | 5/5 |
| A lei inteira | 25/25 | 5/5 |

A lei inteira acertou mais, porém envia muito mais texto a cada pergunta. É o que a página usa.

## Tecnologias

Python, FastAPI, PostgreSQL (pgvector), fastembed, Gemini, React e Vite.

## Rodando no seu computador

Precisa de Python 3.12, Node e uma [chave do Gemini](https://aistudio.google.com/apikey) (há plano gratuito).

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
echo "GEMINI_API_KEY=sua-chave" > .env
cd web && npm install && npm run build && cd ..
.venv/bin/python -m pergunte_cdc.servidor
```

Depois abra http://localhost:8000.

Busca, avaliação e testes precisam das dependências extras:

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pergunte_cdc --importar
.venv/bin/python -m pergunte_cdc "posso devolver uma compra?"
.venv/bin/python -m pytest
```

## Publicando no Render

O arquivo [`render.yaml`](render.yaml) descreve o serviço gratuito. Crie um Blueprint a partir deste
repositório e informe a `GEMINI_API_KEY` quando o Render pedir.

## Avisos

- Isto não é orientação jurídica.
- No plano gratuito, o Google pode usar e ler as perguntas. Não escreva dados pessoais.
