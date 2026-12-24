-- Run after citeproc so superscript styles keep their native spacing.
-- Bibliography entries are not Cite nodes.
function Cite(el)
  return pandoc.Strong({el})
end
