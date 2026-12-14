// RichText.tsx — renders a chat message: prose stays plain (pre-wrapped), and
// fenced ``` code blocks are syntax-highlighted with the editor's palette.
// A fence still open at the end (a reply mid-stream) renders as code too, so
// highlighting appears as the code streams in rather than at the end.

import { Fragment } from "react";
import { highlightLines } from "./highlight";

type Part = { kind: "prose"; text: string } | { kind: "code"; info: string; text: string };

const FENCE = /^\s*(```+|~~~+)\s*(.*)$/;

export function splitFences(src: string): Part[] {
  const parts: Part[] = [];
  let prose: string[] = [];
  let code: string[] | null = null;
  let info = "";
  let marker = "";
  const flushProse = () => {
    if (prose.length) parts.push({ kind: "prose", text: prose.join("\n") });
    prose = [];
  };
  for (const line of src.split("\n")) {
    const m = line.match(FENCE);
    if (code === null) {
      if (m) {
        flushProse();
        code = [];
        marker = m[1];
        info = m[2];
      } else {
        prose.push(line);
      }
    } else if (m && m[1].startsWith(marker[0]) && m[1].length >= marker.length && m[2].trim() === "") {
      parts.push({ kind: "code", info, text: code.join("\n") });
      code = null;
    } else {
      code.push(line);
    }
  }
  if (code !== null) parts.push({ kind: "code", info, text: code.join("\n") });
  flushProse();
  return parts;
}

export default function RichText({ text }: { text: string }) {
  return (
    <>
      {splitFences(text).map((p, i) =>
        p.kind === "prose" ? (
          <span key={i}>{p.text}</span>
        ) : (
          <pre key={i} className="code-block" data-lang={p.info.split(/\s/)[0] || undefined}>
            <code>
              {highlightLines(p.text, p.info).map((spans, li) => (
                <Fragment key={li}>
                  {li > 0 && "\n"}
                  {spans.map((s, si) =>
                    s.cls ? (
                      <span key={si} className={s.cls}>
                        {s.text}
                      </span>
                    ) : (
                      <Fragment key={si}>{s.text}</Fragment>
                    ),
                  )}
                </Fragment>
              ))}
            </code>
          </pre>
        ),
      )}
    </>
  );
}
