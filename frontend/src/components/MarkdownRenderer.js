import CodeBlock from "@/components/CodeBlock";

function parseLanguage(lang) {
  if (!lang) return "text";
  const map = {
    js: "javascript", ts: "typescript", py: "python", rb: "ruby",
    sh: "bash", yml: "yaml", md: "markdown", jsx: "jsx", tsx: "tsx",
  };
  return map[lang] || lang;
}

export default function MarkdownRenderer({ content }) {
  if (!content) return null;

  const parts = content.split(/(```[\s\S]*?```)/g);

  return (
    <div className="space-y-4 animate-fade-in" data-testid="markdown-renderer">
      {parts.map((part, i) => {
        if (part.startsWith("```")) {
          const firstNewline = part.indexOf("\n");
          const lang = part.slice(3, firstNewline).trim();
          const code = part.slice(firstNewline + 1, part.length - 3).trim();
          return <CodeBlock key={i} code={code} language={parseLanguage(lang)} />;
        }

        // Render text with basic markdown
        const lines = part.trim().split("\n");
        if (!lines.length || (lines.length === 1 && !lines[0])) return null;

        return (
          <div key={i} className="prose-invert max-w-none">
            {lines.map((line, j) => {
              if (!line.trim()) return <br key={j} />;
              if (line.startsWith("# "))
                return <h1 key={j} className="text-2xl font-bold text-white mt-4 mb-2" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>{line.slice(2)}</h1>;
              if (line.startsWith("## "))
                return <h2 key={j} className="text-xl font-semibold text-white mt-3 mb-2" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>{line.slice(3)}</h2>;
              if (line.startsWith("### "))
                return <h3 key={j} className="text-lg font-medium text-white mt-2 mb-1" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>{line.slice(4)}</h3>;
              if (line.startsWith("**") && line.endsWith("**"))
                return <p key={j} className="font-semibold text-zinc-100 my-1">{line.slice(2, -2)}</p>;
              if (line.startsWith("- ") || line.startsWith("* "))
                return <p key={j} className="text-zinc-300 pl-4 my-0.5"><span className="text-[#00FF94] mr-2">&#x2022;</span>{renderInline(line.slice(2))}</p>;
              if (/^\d+\.\s/.test(line)) {
                const text = line.replace(/^\d+\.\s/, "");
                const num = line.match(/^(\d+)\./)[1];
                return <p key={j} className="text-zinc-300 pl-4 my-0.5"><span className="text-[#00FF94] mr-2 font-mono text-xs">{num}.</span>{renderInline(text)}</p>;
              }
              return <p key={j} className="text-zinc-300 my-1 leading-relaxed">{renderInline(line)}</p>;
            })}
          </div>
        );
      })}
    </div>
  );
}

function renderInline(text) {
  // Handle inline code and bold
  const parts = text.split(/(`[^`]+`|\*\*[^*]+\*\*)/g);
  return parts.map((p, i) => {
    if (p.startsWith("`") && p.endsWith("`"))
      return <code key={i} className="px-1.5 py-0.5 rounded bg-zinc-800 text-[#00FF94] text-sm font-mono">{p.slice(1, -1)}</code>;
    if (p.startsWith("**") && p.endsWith("**"))
      return <strong key={i} className="text-zinc-100 font-semibold">{p.slice(2, -2)}</strong>;
    return p;
  });
}
