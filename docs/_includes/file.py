@component(attrs=[{"n": "text", "t": "str"}, {"n": "size", "t": "int"}, {"n": "loaded", "t": "bool"},
                  {"n": "origin", "t": "str"}])
class File(Block):
    """📄 A named file on the page — open() reads it; a visitor can bring one in, or take it away."""
    name    = Attr(str)                     # the name open() and the 💾 use
    upload   = Attr(bool)                   # a drop zone and an ⬆ button: the visitor's file becomes this one
    download = Attr(bool)                   # a ⬇ button: the content goes to the visitor's device
    accept  = Attr(str)                     # the kinds an upload takes: ".csv,.json"
    max     = Attr(int, 2000)               # the largest upload, in KB
    source  = Attr("Block")                 # the part whose content this file carries

    @property
    def text(self):
        return str(js.window.lcFileText(self._attr("data-lc-file") or "") or "")

    @property
    def size(self):
        return len(self.text)

    @property
    def loaded(self):
        return self._attr("data-lc-loaded") == "1"

    @property
    def origin(self):
        return self._attr("data-lc-from") or ""
