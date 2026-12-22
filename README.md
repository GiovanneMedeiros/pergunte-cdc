# Pergunte ao Código do Consumidor

Pergunte em português do dia a dia e receba uma resposta em linguagem simples, com os artigos da
Lei 8.078/1990 ao lado para conferir.

## Como funciona

1. A lei, publicada pelo Planalto, é separada por artigo.
2. Uma busca híbrida (significado com pgvector + palavras com a busca em português do PostgreSQL)
   seleciona os artigos mais próximos da pergunta.
3. O Gemini responde usando só esses artigos. Citação de artigo que ele não consultou é descartada,
   e sem citação válida o sistema diz que não sabe.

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

## Tecnologias

Python, FastAPI, PostgreSQL (pgvector), fastembed, Gemini, React e Vite.

## Rodando no seu computador

Precisa de Python 3.12, Node e uma [chave do Gemini](https://aistudio.google.com/apikey) (há plano gratuito).

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
echo "GEMINI_API_KEY=sua-chave" > .env
.venv/bin/python -m pergunte_cdc --importar
cd web && npm install && npm run build && cd ..
.venv/bin/python -m pergunte_cdc.servidor
```

Depois abra http://localhost:8000. A primeira importação baixa o modelo de busca.

Testes: `.venv/bin/python -m pytest`

## Avisos

- Isto não é orientação jurídica.
- No plano gratuito, o Google pode usar e ler as perguntas. Não escreva dados pessoais.
