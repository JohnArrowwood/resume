-- For the markdown and Word versions: keep the words, drop the PDF's layout.
-- Fenced divs and styled spans give up their wrappers, and anything written
-- only for LaTeX (the timeline drawing, spacing, page breaks) is left out.

function Div(d)
  -- The timeline picture is for Word; the markdown version keeps the text list.
  if d.classes:includes("word-only") and FORMAT ~= "docx" then return {} end
  if d.classes:includes("markdown-only") and FORMAT == "docx" then return {} end
  if d.classes:includes("not-in-word") and FORMAT == "docx" then return {} end
  if d.classes:includes("not-in-plain") then return {} end
  -- The PDF labels the technologies line itself; here the label is spelled out.
  if d.classes:includes("detail-tech") and d.content[1] and d.content[1].content then
    local para = d.content[1]
    para.content:insert(1, pandoc.Str("Technologies used: "))
    return pandoc.Para({ pandoc.Emph(para.content) })
  end
  return d.content
end

function Span(s)
  return s.content
end

function RawBlock(r)
  -- Markdown viewers render HTML, so the markdown version keeps it.
  if r.format == "html" and FORMAT == "gfm" then return r end
  if r.format ~= FORMAT then return {} end
end

function RawInline(r)
  if r.format ~= FORMAT then return {} end
end
