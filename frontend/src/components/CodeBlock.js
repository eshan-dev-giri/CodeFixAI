import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { atomDark } from "react-syntax-highlighter/dist/esm/styles/prism";
import { Copy, Check, Download } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useState } from "react";

const EXT_MAP = {
  javascript: "js", typescript: "ts", python: "py", java: "java", go: "go",
  rust: "rs", cpp: "cpp", csharp: "cs", ruby: "rb", php: "php", sql: "sql",
  html: "html", css: "css", bash: "sh", yaml: "yml", json: "json",
  jsx: "jsx", tsx: "tsx", markdown: "md", text: "txt",
};

export default function CodeBlock({ code, language = "javascript" }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const ext = EXT_MAP[language] || "txt";
    const blob = new Blob([code], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `code.${ext}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="relative group rounded-lg overflow-hidden border border-zinc-800" data-testid="code-block">
      <div className="flex items-center justify-between px-4 py-2 bg-zinc-900/80 border-b border-zinc-800">
        <span className="text-xs text-zinc-500 font-mono uppercase">{language}</span>
        <div className="flex items-center gap-1">
          <Button
            variant="ghost"
            size="sm"
            onClick={handleDownload}
            className="h-7 px-2 text-zinc-400 hover:text-zinc-100"
            data-testid="download-code-button"
          >
            <Download className="w-3.5 h-3.5" />
            <span className="ml-1.5 text-xs">Download</span>
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={handleCopy}
            className="h-7 px-2 text-zinc-400 hover:text-zinc-100"
            data-testid="copy-code-button"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-[#00FF94]" /> : <Copy className="w-3.5 h-3.5" />}
            <span className="ml-1.5 text-xs">{copied ? "Copied" : "Copy"}</span>
          </Button>
        </div>
      </div>
      <SyntaxHighlighter
        language={language}
        style={atomDark}
        className="syntax-highlighter"
        customStyle={{
          margin: 0,
          padding: "1rem",
          background: "#0D0D0D",
          fontSize: "0.8125rem",
          lineHeight: "1.7",
        }}
        showLineNumbers
        lineNumberStyle={{ color: "#3f3f46", minWidth: "2.5em" }}
      >
        {code}
      </SyntaxHighlighter>
    </div>
  );
}
