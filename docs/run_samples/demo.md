# 🧩 A page made of components

Plain markdown, loaded by the runtime from a path — and every block below is
one of ours, switched on by a single `{: … }` line.

## 🧪 Quiz

**Q:** What turns this list into a quiz?

- [ ] A script tag.
- [x] The `{: .quiz }` line under it.
- [ ] A special file name.
{: .quiz }

## 🪗 Accordion

```
### 🤔 Where does this page live?
In `docs/run_samples/demo.md` — a plain file, no layout, no front matter.

### 🔗 How is it opened?
`/run.html#src=/run_samples/demo.md` — the runtime fetches it and renders it.
```
{: .accordion }

## 🐍 Run

```python
for name in ["Ada", "Grace", "Guido"]:
    print(f"Hello, {name}! 🎉")
```
{: .run #demo_run }
