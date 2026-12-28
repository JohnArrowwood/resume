-- For PDF (LaTeX) output: render tables with a thin rule between rows.
local function esc(s)
  return (s:gsub("[\\&%%$#_{}~^]", function(c)
    if c == "\\" then return "\\textbackslash{}" end
    if c == "~" then return "\\textasciitilde{}" end
    if c == "^" then return "\\textasciicircum{}" end
    return "\\" .. c
  end))
end

local inlines

local function inline(e)
  if e.t == "Str" then return esc(e.text)
  elseif e.t == "RawInline" then return e.text
  elseif e.t == "Span" and e.identifier ~= "" then
    return "\\hypertarget{" .. e.identifier .. "}{}" .. inlines(e.content)
  elseif e.t == "Space" or e.t == "SoftBreak" then return " "
  elseif e.t == "LineBreak" then return "\\newline "
  elseif e.t == "Strong" then return "\\textbf{" .. inlines(e.content) .. "}"
  elseif e.t == "Emph" then return "\\emph{" .. inlines(e.content) .. "}"
  elseif e.t == "Code" then return "\\texttt{" .. esc(e.text) .. "}"
  elseif e.t == "Link" then
    if e.target:sub(1, 1) == "#" then
      -- Pandoc marks link targets with \\label, which \\hyperref finds and \\hyperlink does not.
      return "\\hyperref[" .. e.target:sub(2) .. "]{" .. inlines(e.content) .. "}"
    end
    return "\\href{" .. e.target:gsub("([#%%])", "\\%1") .. "}{" .. inlines(e.content) .. "}"
  elseif e.content then return inlines(e.content)
  end
  return pandoc.utils.stringify(e)
end

inlines = function(list)
  local out = {}
  for _, e in ipairs(list) do table.insert(out, inline(e)) end
  return table.concat(out)
end

local function cell(blocks)
  local out = {}
  for _, b in ipairs(blocks) do
    if b.content then table.insert(out, inlines(b.content)) end
  end
  return table.concat(out, "\\par ")
end

function Table(t)
  if FORMAT ~= "latex" then return nil end
  if t.widths == nil then t = pandoc.utils.to_simple_table(t) end
  local spec = {}
  for _, w in ipairs(t.widths) do
    table.insert(spec, string.format(">{\\raggedright\\arraybackslash}p{%.3f\\linewidth}", w * 0.94))
  end
  local function row(cells)
    local out = {}
    for _, c in ipairs(cells) do table.insert(out, cell(c)) end
    return table.concat(out, " & ") .. " \\\\"
  end
  local tex = { "\\begin{longtable}[]{@{}" .. table.concat(spec) .. "@{}}",
                "\\toprule", row(t.headers), "\\midrule", "\\endhead" }
  for i, r in ipairs(t.rows) do
    table.insert(tex, row(r))
    table.insert(tex, i < #t.rows and "\\midrule" or "\\bottomrule")
  end
  table.insert(tex, "\\end{longtable}")
  return pandoc.RawBlock("latex", table.concat(tex, "\n"))
end

function Meta(m)
  if FORMAT ~= "latex" then return nil end
  local inc = m["header-includes"] or pandoc.MetaList({})
  if inc.t ~= "MetaList" then inc = pandoc.MetaList({inc}) end
  table.insert(inc, pandoc.MetaBlocks({pandoc.RawBlock("latex",
    "\\usepackage{longtable}\\usepackage{booktabs}\\usepackage{array}\\usepackage{multicol}\\usepackage{tcolorbox}\\tcbuselibrary{skins,breakable}\\usepackage{enumitem}\\usepackage{needspace}\\usepackage{tikz}\\usetikzlibrary{shadows.blur}\\usepackage{fancyhdr}\\usepackage{lastpage}\\definecolor{skillbody}{HTML}{F4F4F4}\\definecolor{skilltitle}{HTML}{E7E7E7}\\definecolor{employerbg}{HTML}{F0F0F0}\\setlength{\\multicolsep}{2pt plus 1pt}")}))
  m["header-includes"] = inc
  return m
end

-- Skill groups: boxes in 1 to 4 columns, each box kept whole.
local function masthead(d)
  local a = d.attributes
  local contact = { [[\char"260E\ ]] .. esc(a.phone or ""),
    [[\char"2709\ \href{mailto:]] .. (a.email or "") .. "}{" .. esc(a.email or "") .. "}" }
  if a.linkedin then
    table.insert(contact, "\\href{https://" .. a.linkedin .. "}{" .. esc(a.linkedin) .. "}")
  end
  if a.website then
    table.insert(contact, "\\href{https://" .. a.website .. "}{" .. esc(a.website) .. "}")
  end
  -- Every page after the first carries the name, phone, and email on the left
  -- and "Page n of N" on the right, so a loose page can be traced back.
  local footer = table.concat({
    "\\pagestyle{fancy}\\fancyhf{}\\renewcommand{\\headrulewidth}{0pt}",
    "\\fancyfoot[L]{\\footnotesize\\color{black!60}" .. esc(a.name or "") .. " · "
      .. esc(a.phone or "") .. " · " .. esc(a.email or "") .. "}",
    "\\fancyfoot[R]{\\footnotesize\\color{black!60}Page \\thepage\\ of \\pageref{LastPage}}",
    "\\thispagestyle{empty}" }, "\n")
  return pandoc.RawBlock("latex", footer .. "\n" .. table.concat({
    "\\noindent\\begin{minipage}[b]{0.64\\linewidth}",
    "{\\fontsize{21}{25}\\selectfont\\bfseries\\color{blue!55!black}\\mbox{" .. esc(a.name or "") .. "}}",
    "\\end{minipage}\\hfill\\begin{minipage}[b]{0.35\\linewidth}\\raggedleft\\footnotesize",
    "\\mbox{" .. table.concat(contact, "}\\\\ \\mbox{") .. "}",
    "\\end{minipage}\\par\\vspace{4pt}",
    "\\noindent{\\color{blue!55!black}\\rule{\\linewidth}{1.2pt}}\\par\\vspace{2pt}" }, "\n"))
end

local function employer_tab(d)
  -- An employer's logo, if it has one, sits at the card's right edge.
  local logo = ""
  if d.attributes["logo"] then
    logo = ",overlay={\\node[anchor=east,inner sep=0pt] at ([xshift=-8pt]frame.east)"
      .. " {\\includegraphics[height=0.45in,width=1.1in,keepaspectratio]{" .. d.attributes["logo"] .. "}};}"
      -- Keep the text clear of the logo's space at the right.
      .. ",right=1.25in"
  end
  -- Keep the tab with the start of its first project: if the tab and a few
  -- lines of that project won't fit, the whole thing moves to the next page.
  local out = { pandoc.RawBlock("latex", "\\Needspace*{10\\baselineskip}"), pandoc.RawBlock("latex",
    "\\begin{tcolorbox}[enhanced,colback=employerbg,colframe=black!40,boxrule=0.8pt,arc=2pt,left=6pt,right=6pt,"
    .. "top=4pt,bottom=4pt,before skip=10pt,after skip=4pt,before upper=\\raggedright\\setlength{\\parskip}{1pt}" .. logo .. "]") }
  -- The dates line is quiet gray; the summary is small.
  local styles = { ["tab-dates"] = "\\small\\color{black!60}", ["tab-summary"] = "\\small " }
  for _, b in ipairs(d.content) do
    local style = b.t == "Div" and styles[b.classes[1]]
    if style then
      table.insert(out, pandoc.RawBlock("latex", "{" .. style .. inlines(b.content[1].content) .. "\\par}"))
    else
      table.insert(out, b)
    end
  end
  table.insert(out, pandoc.RawBlock("latex", "\\end{tcolorbox}"))
  return out
end

local function project_entry(d)
  local out = { pandoc.RawBlock("latex",
    "\\begin{tcolorbox}[enhanced,breakable,colback=white,frame hidden,sharp corners,"
    .. "borderline west={0.8pt}{0pt}{black!40},left=8pt,right=4pt,top=2pt,bottom=2pt,"
    .. "before skip=4pt,after skip=6pt,before upper=\\raggedright\\setlength{\\parskip}{3pt}]") }
  for _, b in ipairs(d.content) do
    if b.t == "Div" and b.classes:includes("detail-tech") then
      table.insert(out, pandoc.RawBlock("latex",
        "{\\footnotesize\\color{black!60}Technologies used: " .. inlines(b.content[1].content) .. "\\par}"))
    else
      table.insert(out, b)
    end
  end
  table.insert(out, pandoc.RawBlock("latex", "\\end{tcolorbox}"))
  return out
end

function Div(d)
  if FORMAT ~= "latex" then return nil end
  if d.classes:includes("employer-tab") then return employer_tab(d) end
  if d.classes:includes("project-entry") then return project_entry(d) end
  if d.classes:includes("not-in-pdf") then return {} end
  if d.classes:includes("word-only") then return {} end
  if d.classes:includes("markdown-only") then return {} end
  if d.classes:includes("masthead") then return masthead(d) end
  if d.classes:includes("skill-groups") or d.classes:includes("project-cards") then
    local columns = tonumber(d.attributes["columns"]) or 3
    if columns == 1 then return d.content end
    local out = { pandoc.RawBlock("latex", "\\raggedcolumns\\begin{multicols}{" .. columns .. "}\\setlength{\\parskip}{4pt}") }
    for _, b in ipairs(d.content) do table.insert(out, b) end
    table.insert(out, pandoc.RawBlock("latex", "\\end{multicols}"))
    -- Breathing room between a pitch and the grid it introduces.
    if d.classes:includes("after-pitch") then
      table.insert(out, 1, pandoc.RawBlock("latex", "\\vspace{6pt}"))
    end
    return out
  elseif d.classes:includes("skill-group") then
    local ai = d.classes:includes("ai")
    local blocks = d.content
    -- Every box's label becomes a title band, ruled off from its body.
    -- The AI section is tinted blue; the others are gray over white.
    local title = inlines(blocks[1].content):gsub("^\\textbf{(.*)}$", "%1")
    local opts = "enhanced,colback=" .. (ai and "blue!4" or "skillbody")
      .. ",colframe=black!25,boxrule=0.5pt,arc=2pt,"
      .. "colbacktitle=" .. (ai and "blue!10" or "skilltitle") .. ",coltitle=black,fonttitle=\\bfseries,"
      .. "titlerule=0.5pt,titlerule style=black!25,toptitle=1pt,bottomtitle=1pt,lefttitle=4pt,"
      .. "left=4pt,right=4pt,top=" .. (ai and "4pt" or "3pt") .. ",bottom=3pt,before skip=0pt,after skip=0pt,"
      .. "after=\\par\\vspace{5pt},before upper=\\raggedright" .. (ai and "" or "\\setlength{\\parskip}{0pt}")
      .. ",title={\\strut " .. title .. "}"
    local rest = {}
    for i = 2, #blocks do table.insert(rest, blocks[i]) end
    blocks = rest
    local out = { pandoc.RawBlock("latex", "\\begin{tcolorbox}[" .. opts .. "]") }
    for _, b in ipairs(blocks) do
      if b.t == "BulletList" then
        local tex = { "\\begin{itemize}[leftmargin=1em,nosep]" }
        for _, item in ipairs(b.content) do
          table.insert(tex, "\\item " .. cell(item))
        end
        table.insert(tex, "\\end{itemize}")
        table.insert(out, pandoc.RawBlock("latex", table.concat(tex, "\n")))
      else
        table.insert(out, b)
      end
    end
    table.insert(out, pandoc.RawBlock("latex", "\\end{tcolorbox}"))
    return out
  elseif d.classes:includes("project-card") and not d.classes:includes("employer") then
    local title = inlines(d.content[1].content)
    local image = d.attributes["image"]
    if image then
      -- Like an article list: the picture in a thin silver frame with a soft
      -- shadow, on the left; the title and tagline beside it, with no box.
      local slot = "1.2in"
      local out = { pandoc.RawBlock("latex",
        "\\noindent\\begin{minipage}[c]{" .. slot .. "}\\centering"
        -- A square frame; the picture fits inside it with at least 1/8 inch of
        -- white on every side, over a soft, blurred shadow.
        .. "\\begin{tikzpicture}\\node[draw=black!25,line width=0.5pt,fill=white,inner sep=0pt,"
        .. "minimum width=0.855in,minimum height=0.855in,"
        .. "blur shadow={shadow blur radius=6pt,shadow blur steps=12,shadow xshift=1.5pt,shadow yshift=-2pt,shadow opacity=10}]"
        .. "{\\includegraphics[width=0.6in,height=0.6in,keepaspectratio]{" .. image .. "}};\\end{tikzpicture}"
        .. "\\end{minipage}\\hspace{8pt}"
        .. "\\begin{minipage}[c]{\\dimexpr\\linewidth-" .. slot .. "-8pt\\relax}\\raggedright"
        .. "\\setlength{\\parskip}{2pt}{\\bfseries\\hypersetup{linkcolor=black}" .. title .. "\\par}") }
      for i = 2, #d.content do table.insert(out, d.content[i]) end
      table.insert(out, pandoc.RawBlock("latex", "\\end{minipage}\\par\\vspace{8pt}"))
      return out
    end
    -- Without a picture: name in a title band, tagline below, in the AI
    -- section's blue, since they are its evidence.
    local out = { pandoc.RawBlock("latex",
      "\\begin{tcolorbox}[enhanced,colback=blue!4,colframe=black!25,boxrule=0.5pt,arc=2pt,"
      .. "colbacktitle=blue!10,coltitle=black,fonttitle=\\bfseries,"
      .. "titlerule=0.5pt,titlerule style=black!25,toptitle=1pt,bottomtitle=1pt,lefttitle=6pt,righttitle=6pt,"
      .. "left=6pt,right=6pt,top=3pt,bottom=3pt,before skip=0pt,after skip=0pt,"
      .. "after=\\par\\vspace{5pt},before upper=\\raggedright,"
      .. "title={\\strut\\raggedright\\hypersetup{linkcolor=black}" .. title .. "}]") }
    for i = 2, #d.content do table.insert(out, d.content[i]) end
    table.insert(out, pandoc.RawBlock("latex", "\\end{tcolorbox}"))
    return out
  elseif d.classes:includes("project-card") then
    local out = { pandoc.RawBlock("latex",
      "\\begin{tcolorbox}[colback=white,colframe=black!25,boxrule=0.5pt,arc=2pt,"
      .. "left=6pt,right=6pt,top=4pt,bottom=4pt,before skip=0pt,after skip=0pt,after=\\par\\vspace{5pt},"
      .. "enhanced,middle=3pt,segmentation style={solid,draw=black!25,line width=0.4pt},"
      .. "before upper=\\raggedright\\setlength{\\parskip}{2pt},"
      .. "before lower=\\raggedright\\setlength{\\parskip}{2pt}]") }
    for i, b in ipairs(d.content) do
      table.insert(out, b)
      -- An employer's name and dates are set off from its projects by a rule.
      if i == 1 and d.classes:includes("employer") and #d.content > 1 then
        table.insert(out, pandoc.RawBlock("latex", "\\tcblower"))
      end
    end
    table.insert(out, pandoc.RawBlock("latex", "\\end{tcolorbox}"))
    return out
  end
end

-- A project card's dates sit at the right edge of its first line.
function Span(s)
  if FORMAT ~= "latex" then return nil end
  if s.classes:includes("small") or s.classes:includes("role") then
    local open = s.classes:includes("small") and "{\\small " or "{\\color{blue!55!black}"
    local out = pandoc.List({ pandoc.RawInline("latex", open) })
    out:extend(s.content)
    out:insert(pandoc.RawInline("latex", "}"))
    return out
  end
  if s.classes:includes("for") then
    local out = pandoc.List({ pandoc.RawInline("latex", "{\\color{black!55}") })
    out:extend(s.content)
    out:insert(pandoc.RawInline("latex", "}"))
    return out
  end
  if not s.classes:includes("dates") then return nil end
  local out = pandoc.List({ pandoc.RawInline("latex", "\\hspace*{\\fill}\\mbox{\\small\\color{black!60}") })
  out:extend(s.content)
  out:insert(pandoc.RawInline("latex", "}"))
  return out
end

-- Keep a section heading on the same page as the start of its content.
function Header(h)
  if FORMAT ~= "latex" or h.level > 4 then return nil end
  -- A heading followed by a pitch only has to bring the pitch's first lines
  -- along; the pitch itself is free to end a page.
  local lines = (h.classes:includes("pitched") or h.level > 2) and 5 or 14
  return { pandoc.RawBlock("latex", "\\Needspace*{" .. lines .. "\\baselineskip}"), h }
end
