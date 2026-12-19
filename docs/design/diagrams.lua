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
