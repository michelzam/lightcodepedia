# 📄 File

A named file, right on the page. Python opens it with a plain `open()`, a
table or a chart reads its rows, and, with two knobs, a visitor can **bring
their own file in** and **take the result away**. Nothing leaves the
browser: the page is not a disk, the file only has a door to one.

## 👀 See it in action

Two dogs come with the page. Press **⬆️** (or drop a file on the box) to
replace them with a CSV of your own; the table follows. **⬇️** hands the file
back to your device: the share sheet on a phone, a download on a computer.
Not sure what an icon does? Hover it, or hold your finger on it.

```csv
name,breed,age
Biscuit,Beagle,3
Scout,Collie,5
```
{: .file #my_dogs name="dogs.csv" upload="true" download="true" accept=".csv" }

[The dogs in the file](#)
{: .datagrid source="my_dogs" #dog_rows height="170" }

```python
rows = open("dogs.csv").read().strip().split("\n")
print(len(rows) - 1, "dogs, first line:", rows[0])
```
{: .run #count_dogs rows="3" }

## 🧰 The knobs

The buttons are icons. Their label is the tooltip on a computer, and what a
long press shows on a phone.

| knob | what it does |
|---|---|
| `name="dogs.csv"` | the name `open()` reads and ⬇️ saves under |
| `upload="true"` | a drop zone and an **⬆️** button that opens the device's file picker: the visitor's file becomes this file's content. **↺** brings the page's own text back |
| `accept=".csv,.json"` | the kinds an upload takes; another kind is refused, with a word |
| `max="2000"` | the largest upload, in KB (2000 by default) |
| `download="true"` | a **⬇️** button: the share sheet on a phone (*Save to Files*), a Save-as dialog where a desktop browser has one, a plain download elsewhere |
| `source="<id>"` | the content is another part's: a dataset's or a query's rows, a pad's text, another file |
| `folded="true"` | the file is there for `open()`, and out of sight |

A file whose name ends in `.csv`, `.json`, `.yaml` or `.yml` is also **rows**:
it answers to its `#id` like a dataset, so `source="my_dogs"` on a table, a
chart or a query reads it, and reads it again at every upload.

## 📥 A pad that absorbs a file

A pad names a file as its `source`: what the visitor brings becomes the
pad's text, ready to edit and to run.

````markdown
```markdown
```
{: .file #my_page name="page.md" upload="true" accept=".md,.txt" }

```markdown
# Nothing yet

Bring a page of yours into the file above.
```
{: .mdpad #absorbed source="my_page" rows="6" }
````
{: .code title="📥 The pad takes what the file receives" }

```markdown
```
{: .file #my_page name="page.md" upload="true" accept=".md,.txt" }

```markdown
# Nothing yet

Bring a page of yours into the file above.
```
{: .mdpad #absorbed source="my_page" rows="6" }

## 📤 A result to take away

A file fed by another part, with only the way out: here the dogs older than
three, whatever file you brought in.

```sql
SELECT name, age FROM my_dogs WHERE age > 3
```
{: .query bind="my_dogs" #seniors }

```csv
```
{: .file #seniors_file name="seniors.csv" source="seniors" download="true" }

## 🧪 What stays true

```gherkin
Feature: A file on the page, with its two doors
  As a page author
  I want a file the visitor can replace and take away
  So that a page works on their data without sending it anywhere

  Scenario: The page's own file, before anyone brings another
    Given the file of dogs
    :::python
    self.file: File = self.page.my_dogs
    :::
    Then it holds the page's own text, under its name
    :::python
    assert self.file.name == "dogs.csv", f"the file is named {self.file.name}"
    assert "Biscuit" in self.file.text or self.file.loaded, "the page's own dogs are gone and nobody brought a file"
    assert self.file.size > 0, "the file is empty"
    :::
    And it offers both doors
    :::python
    assert self.file.upload and self.file.download, "a door is missing: upload and download"
    :::
    And the result file follows its source
    :::python
    out: File = self.page.seniors_file
    assert out.text.startswith("name,age"), "the result file does not carry the query's columns: " + out.text[:40]
    :::
```
{: .feature #file_proof visible="true" status="pending" tags="file" }
