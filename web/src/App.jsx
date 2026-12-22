import { useState } from "react";

const EXEMPLOS = [
  "Me arrependi da compra pela internet. Posso devolver?",
  "A garantia da loja substitui a garantia da lei?",
  "Cobraram um valor errado de mim. O que recebo de volta?",
];

export default function App() {
  const [pergunta, setPergunta] = useState("");
  const [estado, setEstado] = useState({ fase: "vazio" });
  const carregando = estado.fase === "carregando";

  async function perguntar(texto) {
    const limpa = texto.trim();
    if (carregando || limpa.length < 3) return;
    setPergunta(limpa);
    setEstado({ fase: "carregando" });
    try {
      const resposta = await fetch("/api/perguntar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pergunta: limpa }),
      });
      const dados = await resposta.json();
      if (!resposta.ok) {
        throw new Error(typeof dados.detail === "string" ? dados.detail : "Não entendi a pergunta. Reescreva e tente de novo.");
      }
      setEstado({ fase: "pronto", ...dados });
    } catch (erro) {
      const semRede = erro instanceof TypeError || erro instanceof SyntaxError;
      setEstado({ fase: "erro", mensagem: semRede ? "Sem resposta do servidor. Tente de novo." : erro.message });
    }
  }

  const artigos = estado.fase === "pronto" ? estado.artigos : [];

  return (
    <>
      <header className="topo">
        <a href="/">Pergunte ao CDC</a>
        <span>Código de Defesa do Consumidor, Lei 8.078/1990</span>
      </header>

      <main className={estado.fase === "vazio" ? "inicio" : undefined}>
        <h1>Sua dúvida de consumidor, respondida com o artigo da lei.</h1>

        <form
          className="busca"
          onSubmit={(e) => {
            e.preventDefault();
            perguntar(pergunta);
          }}
        >
          <label htmlFor="pergunta" className="oculto">Sua pergunta</label>
          <textarea
            id="pergunta"
            rows={2}
            maxLength={500}
            value={pergunta}
            placeholder="A loja pode se recusar a trocar um produto com defeito?"
            onChange={(e) => setPergunta(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                perguntar(pergunta);
              }
            }}
          />
          <button type="submit" disabled={carregando || pergunta.trim().length < 3}>
            {carregando ? "Perguntando…" : "Perguntar"}
          </button>
        </form>

        {estado.fase === "vazio" && (
          <ul className="exemplos" aria-label="Exemplos de perguntas">
            {EXEMPLOS.map((texto) => (
              <li key={texto}>
                <button type="button" onClick={() => perguntar(texto)}>{texto}</button>
              </li>
            ))}
          </ul>
        )}

        {estado.fase === "vazio" && (
          <blockquote className="folha" cite="https://www.planalto.gov.br/ccivil_03/leis/l8078compilado.htm">
            <p>
              <strong>Art. 49.</strong> O consumidor pode desistir do contrato, <mark>no prazo de 7 dias</mark> a contar de
              sua assinatura ou do ato de recebimento do produto ou serviço, sempre que a contratação de fornecimento de
              produtos e serviços ocorrer fora do estabelecimento comercial, especialmente por telefone ou a domicílio.
            </p>
            <p>
              <strong>Parágrafo único.</strong> Se o consumidor exercitar o direito de arrependimento previsto neste
              artigo, os valores eventualmente pagos, a qualquer título, durante o prazo de reflexão, serão devolvidos,
              de imediato, monetariamente atualizados.
            </p>
          </blockquote>
        )}

        <div aria-live="polite">
          {carregando && <p className="carregando">Procurando nos artigos da lei…</p>}
          {estado.fase === "erro" && <p className="erro">{estado.mensagem}</p>}
          {estado.fase === "pronto" && (
            <div className={artigos.length ? "resultado" : "resultado so"}>
              <section className="resposta">
                <h2>Resposta</h2>
                {estado.resposta.split("\n").filter(Boolean).map((p, i) => <p key={i}>{p}</p>)}
              </section>
              {artigos.length > 0 && (
                <section className="lei">
                  <h2>Na lei</h2>
                  {artigos.map((a, i) => (
                    <details key={a.numero} open={i === 0}>
                      <summary>Artigo {a.numero}</summary>
                      <p>{a.texto}</p>
                    </details>
                  ))}
                </section>
              )}
            </div>
          )}
        </div>
      </main>

      <footer>
        <p>Isto não é orientação jurídica. Para resolver um caso, procure o Procon ou um advogado.</p>
        <p>Não escreva dados pessoais: a IA usada é o Gemini, no plano gratuito, e o Google pode ler as perguntas.</p>
      </footer>
    </>
  );
}
