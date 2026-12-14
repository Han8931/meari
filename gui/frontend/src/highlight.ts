// highlight.ts — syntax highlighting shared by the note editor (fenced code
// inside markdown) and the chat (fenced code in replies).
//
// JS/TS, CSS and HTML use their real Lezer parsers. Rust, Python, Go, shell
// and friends use small StreamLanguage tokenizers in the spirit of the TUI's
// own highlighter (internal/editor): keywords, types, strings, numbers,
// comments and function calls color reliably without a full grammar. Any
// other labeled fence falls back to the language-agnostic rules.
//
// Colors come from CSS classes (tok-*) defined in style.css, so the same
// palette follows the app's dark and light themes in both places.

import { Language, StreamLanguage, type StringStream } from "@codemirror/language";
import { javascript } from "@codemirror/lang-javascript";
import { css } from "@codemirror/lang-css";
import { html } from "@codemirror/lang-html";
import { highlightCode, tagHighlighter, tags as t } from "@lezer/highlight";

/** Maps highlight tags to the tok-* classes styled in style.css. */
export const tokHighlighter = tagHighlighter([
  { tag: [t.keyword, t.controlKeyword, t.definitionKeyword, t.moduleKeyword, t.operatorKeyword], class: "tok-kw" },
  { tag: [t.string, t.special(t.string), t.character, t.regexp], class: "tok-str" },
  { tag: [t.number, t.bool, t.null, t.atom], class: "tok-num" },
  { tag: [t.comment, t.lineComment, t.blockComment, t.docComment], class: "tok-com" },
  { tag: [t.typeName, t.className, t.namespace, t.standard(t.typeName)], class: "tok-type" },
  { tag: [t.function(t.variableName), t.function(t.propertyName), t.definition(t.function(t.variableName))], class: "tok-fn" },
  { tag: [t.meta, t.annotation, t.macroName, t.processingInstruction], class: "tok-meta" },
  { tag: [t.tagName, t.attributeName], class: "tok-type" },
  // Markdown prose.
  { tag: t.heading, class: "tok-heading" },
  { tag: t.emphasis, class: "tok-em" },
  { tag: t.strong, class: "tok-strong" },
  { tag: [t.link, t.url], class: "tok-link" },
  { tag: t.monospace, class: "tok-mono" },
  { tag: t.quote, class: "tok-quote" },
  { tag: [t.processingInstruction, t.contentSeparator], class: "tok-meta" },
]);

interface Rules {
  keywords: string[];
  types?: string[];
  atoms?: string[];
  line?: string; // line comment marker
  block?: [string, string]; // block comment open/close
  quotes?: string; // string delimiters
  hashMeta?: boolean; // Rust-style #[attr] / Python @decorator lines as meta
  decorators?: boolean;
  macros?: boolean; // Rust name! calls
  tripleQuotes?: boolean; // Python """docstrings"""
}

interface St {
  block: boolean;
  triple: string | null;
}

function streamLang(name: string, r: Rules): Language {
  const kw = new Set(r.keywords);
  const ty = new Set(r.types ?? []);
  const at = new Set(r.atoms ?? []);
  const quotes = r.quotes ?? `"'`;
  const token = (s: StringStream, st: St): string | null => {
    if (st.triple) {
      while (!s.eol()) {
        if (s.match(st.triple)) {
          st.triple = null;
          return "string";
        }
        s.next();
      }
      return "string";
    }
    if (st.block && r.block) {
      while (!s.eol()) {
        if (s.match(r.block[1])) {
          st.block = false;
          return "comment";
        }
        s.next();
      }
      return "comment";
    }
    if (s.eatSpace()) return null;
    if (r.line && s.match(r.line)) {
      s.skipToEnd();
      return "comment";
    }
    if (r.block && s.match(r.block[0])) {
      st.block = true;
      return token(s, st);
    }
    if (r.hashMeta && s.match(/^#!?\[/)) {
      let depth = 1;
      while (!s.eol() && depth > 0) {
        const c = s.next();
        if (c === "[") depth++;
        else if (c === "]") depth--;
      }
      return "meta";
    }
    if (r.decorators && s.sol() && s.match(/^@[\w.]+/)) return "meta";
    if (r.tripleQuotes && (s.match('"""') || s.match("'''"))) {
      st.triple = s.current().slice(-3);
      return token(s, st);
    }
    const ch = s.peek() ?? "";
    if (quotes.includes(ch)) {
      // Rust lifetimes ('a) are not char literals.
      if (name === "rust" && ch === "'" && s.match(/^'[A-Za-z_]\w*(?!')/)) return "typeName";
      s.next();
      let escaped = false;
      while (!s.eol()) {
        const c = s.next();
        if (c === ch && !escaped) break;
        escaped = !escaped && c === "\\";
      }
      return "string";
    }
    if (s.match(/^(0x[\da-fA-F_]+|0b[01_]+|\d[\d_]*(\.\d[\d_]*)?([eE][+-]?\d+)?)[a-zA-Z0-9]*/)) return "number";
    if (s.match(/^[A-Za-z_]\w*/)) {
      const w = s.current();
      if (r.macros && s.peek() === "!") {
        s.next();
        return "macroName";
      }
      if (kw.has(w)) return "keyword";
      if (at.has(w)) return "atom";
      if (ty.has(w)) return "typeName";
      // A call wins over the capitalized-type guess: Go's exported Sum(…).
      if (s.match(/^\s*\(/, false)) return "variableName.function";
      if (/^[A-Z][A-Za-z0-9]*$/.test(w) && w.length > 1) return "typeName";
      return null;
    }
    s.next();
    return null;
  };
  return StreamLanguage.define<St>({
    name,
    startState: () => ({ block: false, triple: null }),
    token,
  });
}

const rust = streamLang("rust", {
  keywords: ("as async await break const continue crate dyn else enum extern fn for if impl in let loop " +
    "match mod move mut pub ref return self Self static struct super trait type unsafe use where while").split(" "),
  types: "i8 i16 i32 i64 i128 isize u8 u16 u32 u64 u128 usize f32 f64 bool char str String Vec Option Result Box".split(" "),
  atoms: "true false None Some Ok Err".split(" "),
  line: "//",
  block: ["/*", "*/"],
  quotes: `"'`,
  hashMeta: true,
  macros: true,
});

const python = streamLang("python", {
  keywords: ("and as assert async await break class continue def del elif else except finally for from global " +
    "if import in is lambda nonlocal not or pass raise return try while with yield match case").split(" "),
  types: "int float str bool list dict set tuple bytes object type".split(" "),
  atoms: "True False None self cls".split(" "),
  line: "#",
  quotes: `"'`,
  decorators: true,
  tripleQuotes: true,
});

const go = streamLang("go", {
  keywords: ("break case chan const continue default defer else fallthrough for func go goto if import " +
    "interface map package range return select struct switch type var").split(" "),
  types: ("bool byte complex64 complex128 error float32 float64 int int8 int16 int32 int64 rune string " +
    "uint uint8 uint16 uint32 uint64 uintptr any").split(" "),
  atoms: "true false nil iota".split(" "),
  line: "//",
  block: ["/*", "*/"],
  quotes: "\"'`",
});

const shell = streamLang("shell", {
  keywords: "if then else elif fi for while do done case esac function in return export local".split(" "),
  line: "#",
  quotes: `"'`,
});

const generic = streamLang("code", {
  keywords: [],
  line: "//",
  block: ["/*", "*/"],
  quotes: "\"'`",
});

const hashGeneric = streamLang("code", {
  keywords: [],
  line: "#",
  quotes: `"'`,
});

/** Picks a language for a fence's info string ("rust", "py", "ts {1,3}"…). */
export function languageFor(info: string): Language | null {
  const lang = info.trim().split(/[\s,{]/)[0].toLowerCase();
  switch (lang) {
    case "":
    case "text":
    case "plain":
    case "txt":
    case "mermaid":
      return null;
    case "rust":
    case "rs":
      return rust;
    case "python":
    case "py":
      return python;
    case "go":
    case "golang":
      return go;
    case "bash":
    case "sh":
    case "shell":
    case "zsh":
    case "console":
      return shell;
    case "js":
    case "javascript":
    case "jsx":
    case "mjs":
      return javascript({ jsx: true }).language;
    case "ts":
    case "typescript":
    case "tsx":
      return javascript({ typescript: true, jsx: lang === "tsx" }).language;
    case "json":
      return javascript().language;
    case "css":
      return css().language;
    case "html":
    case "xml":
    case "svg":
      return html().language;
    case "yaml":
    case "yml":
    case "toml":
    case "ini":
    case "conf":
      return hashGeneric;
    default:
      return generic;
  }
}

/** A run of highlighted text: its classes ("" for plain) and text. */
export interface Span {
  cls: string;
  text: string;
}

/**
 * Highlights code for static display (the chat), as lines of spans. With no
 * known language the code comes back as single plain spans per line.
 */
export function highlightLines(code: string, info: string): Span[][] {
  const lang = languageFor(info);
  const lines: Span[][] = [[]];
  if (!lang) {
    return code.split("\n").map((l) => [{ cls: "", text: l }]);
  }
  highlightCode(
    code,
    lang.parser.parse(code),
    tokHighlighter,
    (text, cls) => lines[lines.length - 1].push({ cls, text }),
    () => lines.push([]),
  );
  return lines;
}
