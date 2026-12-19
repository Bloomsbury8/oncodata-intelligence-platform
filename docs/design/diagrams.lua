-- Only HTML: replace the native figure's image after Quarto resolves its caption
-- and identifier. The SVG is still the source image for non-HTML output.
local fragments
local registered = false
local function get_fragments()
  if fragments then return fragments end
  local path = quarto.project.directory .. "/design/diagram-fragments.json"
  local file, err = io.open(path, "r")
  if not file then error("OncoData diagrams: " .. tostring(err)) end
  fragments = pandoc.json.decode(file:read("*a"))
  file:close()
  return fragments
end
function Image(el)
  if not quarto.doc.is_format("html") then return nil end
  local src = el.src:gsub("^%./", "")
  while src:sub(1,3) == "../" do src = src:sub(4) end
  local stem = src:match("^figures/([%w%-_]+)%.svg$")
  if not stem then return nil end
  local fragment = get_fragments()[stem]
  if not fragment then return nil end
  if not registered then
    quarto.doc.add_html_dependency({name="oncodata-diagrams", version="1", scripts={"diagrams.js"}})
    registered = true
  end
  return pandoc.RawInline("html", fragment)
end

-- Semantic technical typography in tables. The same reviewed vocabulary is
-- consumed by the two diagram renderers. Only plain inline runs are marked;
-- links, citations, code and other explicit roles stay untouched.
local vocabulary
local function get_vocabulary()
  if vocabulary then return vocabulary end
  local file, err = io.open(quarto.project.directory .. "/design/technical-terms.json", "r")
  if not file then error("OncoData technical typography: " .. tostring(err)) end
  vocabulary = pandoc.json.decode(file:read("*a"))
  file:close()
  table.sort(vocabulary, function(a,b) return #a > #b end)
  return vocabulary
end

local function is_word(s, pos)
  local byte = s:byte(pos)
  if pos < 1 or pos > #s or not byte then return false end
  -- Treat non-ASCII UTF-8 bytes conservatively as part of a word.
  return byte >= 128 or s:sub(pos,pos):match("[%w_]") ~= nil
end

local function append_plain(out, s)
  local pos = 1
  while pos <= #s do
    local a,b = s:find(" +",pos)
    if not a then out:insert(pandoc.Str(s:sub(pos))); break end
    if a > pos then out:insert(pandoc.Str(s:sub(pos,a-1))) end
    for _ = a,b do out:insert(pandoc.Space()) end
    pos = b+1
  end
end

local function mark_plain(out, s)
  local cursor = 1
  while cursor <= #s do
    local start, finish
    for _, term in ipairs(get_vocabulary()) do
      local from = cursor
      while from <= #s do
        local a,b = s:find(term,from,true)
        if not a then break end
        if not is_word(s,a-1) and not is_word(s,b+1) then
          if not start or a < start or (a == start and b > finish) then
            start,finish = a,b
          end
          break
        end
        from = a+1
      end
    end
    if not start then append_plain(out,s:sub(cursor)); break end
    append_plain(out,s:sub(cursor,start-1))
    local role = pandoc.Inlines({})
    append_plain(role,s:sub(start,finish))
    out:insert(pandoc.Span(role,pandoc.Attr("",{"od-technical"})))
    cursor = finish+1
  end
end

local function mark_inlines(inlines)
  local out = pandoc.Inlines({})
  local run = {}
  local function flush()
    if #run > 0 then mark_plain(out,table.concat(run)); run = {} end
  end
  for _, inline in ipairs(inlines) do
    if inline.t == "Str" then run[#run+1] = inline.text
    elseif inline.t == "Space" then run[#run+1] = " "
    else
      flush()
      out:insert(inline)
    end
  end
  flush()
  -- Avoid descending into new spans, but handle original nested emphasis.
  return out
end

function Table(el)
  if not quarto.doc.is_format("html") then return nil end
  -- Apply to cell contents only: captions and citation labels retain their style.
  local function cells(rows)
    for _, row in ipairs(rows) do
      for _, cell in ipairs(row.cells) do
        cell.contents = cell.contents:walk({
          traverse = "topdown",
          Cite = function(x) return x, false end,
          Link = function(x) return x, false end,
          Code = function(x) return x, false end,
          Span = function(x)
            if x.classes:includes("od-technical") then return x, false end
          end,
          Inlines = mark_inlines
        })
      end
    end
  end
  cells(el.head.rows)
  for _, body in ipairs(el.bodies) do
    cells(body.head)
    cells(body.body)
  end
  cells(el.foot.rows)
  return el
end
