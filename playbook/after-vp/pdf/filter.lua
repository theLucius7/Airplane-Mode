-- 把 after-vp.md 和各场学习单排成一份 PDF 时用的 pandoc 过滤器。
--   1. 第一个一级标题当作书名；正文的标题各升一级，学习单的标题不动，每张另起一页。
--   2. 表格按各列内容分配列宽，取让整张表最矮的分法，表头加粗。
--   3. 引用块换成 note 框，代码块换成可断行的等宽块。
--   4. 上下标数字交给 LaTeX 排，免得字体缺字。
--   5. 指向仓库里其他文件的相对链接在 PDF 里点不开：整行都是链接的导航行删掉，其余只留文字。
--   6. 标题和紧跟着的表格开头留在同一页。
--   7. 表格的最后一行不单独落到下一页。

local stringify = pandoc.utils.stringify

-- 表格里的字宽：半角字符算 1，全角算 2。表格用开明式标点，句号、问号、叹号以外的标点只占半个字。
local function set(s)
  local t = {}
  for _, c in utf8.codes(s) do t[c] = true end
  return t
end
local HALF_PUNCT = set('，；：、（）“”‘’《》')
local NO_START = set('，。、；：！？）》”’')  -- 不能排在行首，跟着前一个字走
local NO_END = set('（《“‘')              -- 不能排在行尾，带着后一个字走

local function char_width(c)
  if HALF_PUNCT[c] then return 1 end
  return (c >= 0x2E80 or c == 0x2014 or c == 0x2026) and 2 or 1
end

local function width(s)
  local w = 0
  for _, c in utf8.codes(s) do w = w + char_width(c) end
  return w
end

-- 把一格文字切成断不开的小段，记下每段的宽度。汉字一字一段，连写的拉丁字母、数字和符号是一段，
-- 标点并进相邻的那一段。空格记成 0，排在行首时不占位置。
local function tokens(s)
  local out, glue, prev_latin = {}, false, false
  for _, c in utf8.codes(s) do
    if c == 0x20 or c == 0x0A or c == 0x3000 then
      out[#out + 1] = 0
      glue, prev_latin = false, false
    else
      local latin = c < 0x2E80 and not HALF_PUNCT[c]
      local last = out[#out]
      if last and last > 0 and (glue or NO_START[c] or (latin and prev_latin)) then
        out[#out] = last + char_width(c)
      else
        out[#out + 1] = char_width(c)
      end
      glue, prev_latin = NO_END[c] or false, latin
    end
  end
  return out
end

-- 这一格在给定的宽度下折成几行，最后一行有多宽。
local function wrap(toks, w)
  local lines, cur = 1, 0
  for _, t in ipairs(toks) do
    if t == 0 then
      if cur > 0 then cur = cur + 1 end
    else
      if cur > 0 and cur + t > w then lines, cur = lines + 1, 0 end
      cur = cur + t
    end
  end
  return lines, cur
end

local LINE = 110  -- 版心宽 174 mm，小五号字一行大约放 110 个半角字符

-- 给定列宽时这张表有多高。每行的高度取最高的那一格，乘 100 作主项；
-- 次项是各格自己要折几行。折成两行、第二行只剩一两个字的，罚得重一些。
-- 折行按宽度减 1 算，给估不准的地方留一点余量。memo 记住算过的（格子，宽度）。
local function cost(cells, w, memo)
  local c = 0
  for i, row in ipairs(cells) do
    local h = 1
    for j, cell in ipairs(row) do
      local key = (i * 64 + j) * 512 + w[j]
      local m = memo[key]
      if not m then
        m = { wrap(cell.toks, w[j] - 1) }
        memo[key] = m
      end
      if m[1] > h then h = m[1] end
      c = c + math.max(1, cell.len / w[j])
      if m[1] > 1 and m[2] <= 5 then c = c + (m[1] == 2 and 30 or 2) end
    end
    c = c + 100 * h
  end
  return c
end

-- 列宽：放得下就按内容定宽；放不下就找让整张表最矮的分法。
-- 先给每列留够断不开的最长一段，再把剩下的宽度一格一格分给最能压低表高的列，最后两两挪动修整。
local function column_widths(header, rows)
  local n = #header
  local cells, nat, lo, memo = {}, {}, {}, {}
  local all = { header }
  for _, row in ipairs(rows) do all[#all + 1] = row end
  for j = 1, n do nat[j], lo[j] = 0, 4 end
  for i, row in ipairs(all) do
    cells[i] = {}
    for j = 1, n do
      local s = stringify(row[j])
      local cell = { toks = tokens(s), len = width(s) + 1 }
      cells[i][j] = cell
      nat[j] = math.max(nat[j], cell.len)
      for _, t in ipairs(cell.toks) do lo[j] = math.max(lo[j], t + 2) end
    end
  end
  for j = 1, n do lo[j] = math.min(lo[j], nat[j]) end
  local avail = LINE - 2 * n
  local w, sum = {}, 0
  for j = 1, n do sum = sum + nat[j] end
  if sum <= avail then
    for j = 1, n do w[j] = nat[j] end
  else
    local left = avail
    for j = 1, n do
      w[j] = lo[j]
      left = left - w[j]
    end
    while left > 0 do
      local best, pick
      for j = 1, n do
        if w[j] < nat[j] then
          w[j] = w[j] + 1
          local c = cost(cells, w, memo)
          w[j] = w[j] - 1
          if not best or c < best then best, pick = c, j end
        end
      end
      if not pick then break end
      w[pick] = w[pick] + 1
      left = left - 1
    end
    local best = cost(cells, w, memo)
    local moved = true
    while moved do
      moved = false
      for _, step in ipairs({ 6, 4, 3, 2, 1 }) do
        for a = 1, n do
          for b = 1, n do
            if a ~= b and w[a] - step >= lo[a] and w[b] + step <= nat[b] then
              w[a], w[b] = w[a] - step, w[b] + step
              local c = cost(cells, w, memo)
              if c < best - 1e-9 then
                best, moved = c, true
              else
                w[a], w[b] = w[a] + step, w[b] - step
              end
            end
          end
        end
      end
    end
  end
  -- 表头和第一行各折几行，留给下面算“表格开头要占多高”。
  local tall = { 1, 1 }
  for i = 1, math.min(2, #cells) do
    for j = 1, n do
      tall[i] = math.max(tall[i], (wrap(cells[i][j].toks, w[j] - 1)))
    end
  end
  sum = 0
  for j = 1, n do sum = sum + w[j] end
  for j = 1, n do w[j] = w[j] / sum end
  return w, tall
end

-- 长度都按 pt 估。表格里一行 11.4，单行的格子连上下留白 13.4，表头另加上下两条线。
local ROW, PAD, RULES, TEXT = 11.4, 2, 10, 14.1

-- longtable 只保证表头和第一行的第一行字不分家。第一行折了几行、当前页又只剩一点地方时，
-- 表头会在下一页多印一遍，或者把上面的标题单独留在页尾。所以先算出表格开头要多高，交给 \Needspace。
-- 要用大写的 \Needspace：它按页面实际剩下的高度判断；小写的 \needspace 靠伸缩胶估计，会让页面提前很多就换页。
local function table_head_height(tall)
  return 5 + RULES + 2 * PAD + (tall[1] + tall[2]) * ROW + 6
end

local function size_table(tbl)
  local st = pandoc.utils.to_simple_table(tbl)
  local tall
  st.widths, tall = column_widths(st.header, st.rows)
  for j, cell in ipairs(st.header) do
    st.header[j] = cell:walk({
      Plain = function(p) return pandoc.Plain({ pandoc.Strong(p.content) }) end,
    })
  end
  local out = pandoc.utils.from_simple_table(st)
  out.attr = pandoc.Attr('', { 'sized' })
  return out, table_head_height(tall)
end

local function needspace(pt)
  return pandoc.RawBlock('latex', string.format('\\Needspace*{%dpt}', math.ceil(pt)))
end

-- 顶层的表格在 restructure 里已经排过；嵌在列表或引用里的在这里补上。
function Table(tbl)
  if tbl.attr.classes:includes('sized') then return nil end
  local out, need = size_table(tbl)
  return { needspace(need), out }
end

function BlockQuote(el)
  local blocks = pandoc.List({ pandoc.RawBlock('latex', '\\begin{note}') })
  blocks:extend(el.content)
  blocks:insert(pandoc.RawBlock('latex', '\\end{note}'))
  return blocks
end

function CodeBlock(el)
  return pandoc.RawBlock('latex', '\\begin{code}\n' .. el.text .. '\n\\end{code}')
end

local ESCAPE = {
  ['\\'] = '\\textbackslash{}', ['{'] = '\\{', ['}'] = '\\}', ['$'] = '\\$', ['&'] = '\\&',
  ['#'] = '\\#', ['^'] = '\\textasciicircum{}', ['_'] = '\\_', ['%'] = '\\%',
  ['~'] = '\\textasciitilde{}',
}

-- 行内代码：长的允许在斜杠、连字符、下划线后面断行。
function Code(el)
  local long = #el.text > 16
  local out = el.text:gsub('[\\{}$&#^_%%~/-]', function(c)
    local e = ESCAPE[c] or c
    if long and (c == '/' or c == '-' or c == '_') then e = e .. '\\allowbreak{}' end
    return e
  end)
  return pandoc.RawInline('latex', '\\inlinecode{' .. out .. '}')
end

local SUP = {
  [0x2070] = '0', [0x00B9] = '1', [0x00B2] = '2', [0x00B3] = '3', [0x2074] = '4',
  [0x2075] = '5', [0x2076] = '6', [0x2077] = '7', [0x2078] = '8', [0x2079] = '9',
}
local SUB = { [0x1D62] = 'i', [0x2C7C] = 'j', [0x208B] = '-' }

function Str(el)
  local out, plain, kind, run = pandoc.List(), {}, nil, {}
  local function flush_plain()
    if #plain > 0 then out:insert(pandoc.Str(table.concat(plain))); plain = {} end
  end
  local function flush_run()
    if kind then
      local tex = '\\text' .. kind .. 'script{' .. table.concat(run) .. '}'
      out:insert(pandoc.RawInline('latex', tex))
      kind, run = nil, {}
    end
  end
  for _, c in utf8.codes(el.text) do
    local k = SUP[c] and 'super' or (SUB[c] and 'sub' or nil)
    if k then
      flush_plain()
      if kind ~= k then flush_run() end
      kind = k
      run[#run + 1] = SUP[c] or SUB[c]
    else
      flush_run()
      plain[#plain + 1] = utf8.char(c)
    end
  end
  flush_run()
  flush_plain()
  if #out == 1 and out[1].t == 'Str' then return nil end
  return out
end

local function is_local(target)
  return not (target:match('^%a+://') or target:match('^#'))
end

function Link(el)
  if not is_local(el.target) then return nil end
  local card = el.target:match('after%-vp/%d%d%d%d%-(%d%d%-%d%d)[^/]*%.md$')
  if card then
    el.target = '#card-' .. card
    return el
  end
  -- 链接文字本身就是文件路径的，和行内代码排成一个样子。
  local text = stringify(el.content)
  local one_word = #el.content == 1 and el.content[1].t == 'Str'
  if one_word and text:match('^[%w%._/%-]+$') and text:match('[%./]') then
    return Code(pandoc.Code(text))
  end
  return el.content
end

-- 整段只有链接和分隔符的是导航行。
local function is_nav(para)
  local links = 0
  for _, x in ipairs(para.content) do
    if x.t == 'Link' then
      links = links + 1
    elseif not (x.t == 'Space' or x.t == 'SoftBreak' or (x.t == 'Str' and x.text == '·')) then
      return false
    end
  end
  return links > 0
end

local function latex(inlines)
  return pandoc.write(pandoc.Pandoc({ pandoc.Plain(inlines) }), 'latex')
end

-- 标题、导航行和表格要看前后文，放在整篇文档这一层处理，并且排在上面那些替换之前。
local function restructure(doc)
  local blocks, in_cards, titled = pandoc.List(), false, false
  -- keep：刚排下的标题。后面紧跟表格（中间至多隔一段话）时，标题、这段话和表格开头要留在同一页。
  local keep
  for _, b in ipairs(doc.blocks) do
    if b.t == 'Para' and is_nav(b) then
      -- 丢掉
    elseif b.t == 'Header' then
      keep = nil
      local date = b.level == 1 and stringify(b.content):match('^(%d%d%-%d%d) ·')
      if b.level == 1 and not titled then
        doc.meta.title = pandoc.MetaInlines(b.content)
        titled = true
      else
        local mark
        if date then
          in_cards = true
          b.identifier = 'card-' .. date
          mark = date .. ' 学习单'
          blocks:insert(pandoc.RawBlock('latex', '\\clearpage'))
        else
          if not in_cards then
            b.level = b.level - 1
            if b.level == 1 then mark = latex(b.content) end
          end
          -- 大标题后面至少留六行正文的位置，不让它贴着页尾。
          blocks:insert(b.level == 1 and needspace(42 + 6 * TEXT) or pandoc.RawBlock('latex', ''))
          keep = { at = #blocks, height = b.level == 1 and 42 or 32 }
        end
        blocks:insert(b)
        if mark then blocks:insert(pandoc.RawBlock('latex', '\\markboth{' .. mark .. '}{}')) end
      end
    elseif b.t == 'Table' then
      local out, need = size_table(b)
      if keep then
        local floor = keep.height == 42 and 42 + 6 * TEXT or 0
        blocks[keep.at] = needspace(math.max(keep.height + need, floor))
      else
        blocks:insert(needspace(need))
      end
      blocks:insert(out)
      keep = nil
    elseif b.t == 'Para' and keep and not keep.para then
      keep.para = true
      keep.height = keep.height + math.ceil(width(stringify(b)) / 92) * TEXT + 6
      blocks:insert(b)
    else
      keep = nil
      blocks:insert(b)
    end
  end
  doc.blocks = blocks
  return doc
end

-- 表格的最后一行不单独落到下一页：倒数第二行的行尾换成 \\*，longtable 就不在最后两行之间分页。
-- 行尾是写 LaTeX 的那一步加的，在表格元素上改不到，所以等格子里的内容都换完，把表格写成 LaTeX 再改。
-- 只有三行以上的表格才改，短表格本来就由 \Needspace 管着。
local function keep_last_rows(tbl)
  local tex = pandoc.write(pandoc.Pandoc({ tbl }), 'latex-smart')
  local mark = '\\endlastfoot\n'
  local _, head_end = tex:find(mark, 1, true)
  if not head_end then return nil end
  local ends, from = {}, head_end + 1
  while true do
    local _, e = tex:find(' \\\\\n', from, true)
    if not e then break end
    ends[#ends + 1] = e
    from = e + 1
  end
  if #ends < 3 then return nil end
  local at = ends[#ends - 1]
  return pandoc.RawBlock('latex', tex:sub(1, at - 1) .. '*' .. tex:sub(at))
end

return {
  { Pandoc = restructure },
  {
    Table = Table, BlockQuote = BlockQuote, CodeBlock = CodeBlock,
    Code = Code, Str = Str, Link = Link,
  },
  { Table = keep_last_rows },
}
