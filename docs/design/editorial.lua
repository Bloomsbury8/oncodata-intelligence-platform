-- Expose the resolved book title to the native title-block partial.
-- On the cover, use the existing H1 to avoid duplicating the project name.
function Meta(meta)
  if not quarto.doc.is_format("html") or not meta.book or not meta.book.title then
    return nil
  end
  local project = meta.book.title
  meta["od-project-author"] = meta.book.author
  if meta["od-project-disciplines"] and pandoc.utils.stringify(meta.title or "") == pandoc.utils.stringify(project) then
    meta.subtitle = meta["od-project-disciplines"]
  end
  if pandoc.utils.stringify(meta.title or "") == pandoc.utils.stringify(project) then
    meta["od-project-cover"] = pandoc.MetaBool(true)
  else
    meta["od-project-brand"] = project
    -- Use the shared compact identity on every interior page.
    meta["od-portfolio-header"] = pandoc.MetaBool(true)
  end
  return meta
end
