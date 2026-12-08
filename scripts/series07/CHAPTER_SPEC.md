# 夜行十部 · 章节法源创作规范（子代理必读）

## 任务
为《{书名}》（书号 {id}，第 {seq} 部）创作 50 章，写入 `scripts/series07/b{seq:02d}cMM.py`（MM=01..50），
每章一个文件，导出 `CHAPTER` dict。**参照 `scripts/series07/b01c01.py` 为标准模板**。

## 硬约束（违反即返工）
1. **每章 5 节**，正文汉字数 **≥ 2900**（用 `re.findall(r'[\u4e00-\u9fff]', lead+所有正文)` 统计），目标 2900–3400。
2. **结构**：每章 dict 字段 `no, vol, title, slug, motif, plate, caption, lead, poem, sections`。
   - `no`：章号（1..50）；`vol`：卷号 1..6，按章号分段（1-8→卷1，9-16→卷2，17-25→卷3，26-33→卷4，34-42→卷5，43-50→卷6）。
   - `title`：四字章题（如「两点一按」）；`slug`：章题去标点。
   - `motif`：从该书指定母题数组中轮换选用。
   - `plate`：图版母题描述（≤20字，只写画面真有的）。
   - `caption`：图注（≤28 汉字，只写画面里确实存在的东西）。
   - `lead`：本章导读，一句，含具体的人+事+悬念，约 60-90 字。
   - `poem`：本章专属六行短诗，当代口语，不跨章复用、不模板化。
   - `sections`：5 个 `(节题, [段落...])` 元组；节题用「一 · 听车」体例（如「一 · 两点零七」）；每节 5-7 段，每段 100-180 字。
3. **原创红线**：人物、地名、机构、器物名一律原创；不取材、不改编、不影射任何既有作品；主线独立成立。
4. **禁英文**：正文不得出现任何英文单词（含 prepared/summary 之类）；数字用阿拉伯数字；中文引号用「」，书名号《》，破折号——，省略号……。
5. **内容质量**：每章有信息增量、不注水、不同义反复；章末留钩子，下章开头接住；开卷有益、一气可读。
6. **书体**：每章一诗一图，诗图编号即指纹；图注 ≤28 字且与 plate 画面相符。

## 各书设定（题材/主角/母题）
见 `scripts/series07/gen_meta.py.oneshot` 对应条目的 position/genre/motif/volumes，或 `b{seq:02d}.py` 的 BOOK 元数据。
每书主角与配角自行原创设定，全书 50 章人物连贯、主线完整闭环。

## 验收
写完后用以下命令自检，全部通过才算完成：
```
PY=/c/Users/Administrator/miniconda3/envs/pyside6_nova/python.exe
PYTHONPATH=scripts $PY -c "
import re,glob,importlib
fs=sorted(glob.glob('scripts/series07/b{seq:02d}c[0-9][0-9].py'))
print('章数',len(fs))
tot=0
for f in fs:
    ch=importlib.import_module('series07.'+f.split('/')[-1][:-3]).CHAPTER
    txt=ch['lead']+''.join(p for _,ps in ch['sections'] for p in ps)
    n=len(re.findall(r'[\u4e00-\u9fff]',txt)); tot+=n
    assert n>=2900, (f,n)
    assert len(ch['poem'])==6 and len(ch['sections'])==5, f
    assert not re.findall(r'[A-Za-z]{3,}',txt), f
print('总汉字',tot)
"
```
总汉字须 ≥ 145000（目标 150000，留 5000 余量）。
