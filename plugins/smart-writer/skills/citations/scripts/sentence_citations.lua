-- Run before citeproc. Change the export AST only, leaving the reviewed bytes intact.
local function unwrap(el)
  if #el.content == 2 and el.content[1].t == 'Cite' and
     el.content[2].t == 'Str' and el.content[2].text:match('^[.!?]$') then
    return el.content
  end
  if #el.content == 1 and el.content[1].t == 'Cite' then
    return el.content[1]
  end
end

local function space(x)
  return x and (x.t == 'Space' or x.t == 'SoftBreak')
end

local function stop(x)
  return x and x.t == 'Str' and
    (x.text:match('^[.!?]') or x.text:match('^؟') or x.text:match('^。'))
end

local function sentence_citations(xs)
  -- Work right to left so that removing spaces does not invalidate pending indices.
  for i = #xs, 1, -1 do
    local cite = xs[i]
    if cite.t == 'Cite' then
      local function reject(reason)
        error('Smart Writer citation @' .. cite.citations[1].id .. ': ' .. reason ..
          ' Rephrase the claim and end it with **[@Key]**. Group sources as **[@A; @B]**.')
      end
      for _, c in ipairs(cite.citations) do
        if c.mode == 'AuthorInText' then reject('narrative citation requires author review.') end
      end
      local j = i + 1
      while space(xs[j]) do j = j + 1 end
      local k = i - 1
      while space(xs[k]) do k = k - 1 end
      local prev = xs[k]
      if not prev then reject('missing preceding claim.') end
      if stop(xs[j]) then
        while j > i + 1 do table.remove(xs, i + 1); j = j - 1 end
      elseif prev.t == 'Str' and prev.text:match('[.!?]$') and
             (#prev.text > 1 or k > 1) then
        -- A legacy marker placed after an existing sentence stop.
        local mark = prev.text:sub(-1)
        prev.text = prev.text:sub(1, -2)
        table.insert(xs, i + 1, pandoc.Str(mark))
      elseif not xs[j] then
        table.insert(xs, i + 1, pandoc.Str('.'))
      else
        reject('ambiguous mid-sentence placement.')
      end
      if not space(xs[i-1]) then table.insert(xs, i, pandoc.Space()) end
    end
  end
  return xs
end

return {{Strong=unwrap}, {Inlines=sentence_citations}}
