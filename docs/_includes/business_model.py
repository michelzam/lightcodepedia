@component()
class BusinessModel(Block):
    """📐 A business model canvas — the nine blocks in their places, linked to personas (@Name) and hypotheses ({H1})."""
    personas   = Attr("Dataset")              # the dataset whose rows are the personas a @Name points at (name, photo, role)
    hypotheses = Attr("Dataset")              # the dataset whose rows are the hypotheses a {H1} points at (id, status, claim)
    related    = Attr(str)                    # other datasets whose rows the panel lists when they mention a tapped name or id

    @personas.getter
    def personas(self):
        return _lc_ref(self, "personas")

    @hypotheses.getter
    def hypotheses(self):
        return _lc_ref(self, "hypotheses")

    @property
    def data(self):
        return _lc_doc_data(self)

    @property
    def missing(self):
        """the {ids} and @names nobody answers to — a proof asserts it is empty"""
        v = self._attr("data-missing") or ""
        return [x for x in v.split(",") if x]

    @property
    def cites(self):
        """the hypothesis ids its items name, in order"""
        v = self._attr("data-cites") or ""
        return [x for x in v.split(",") if x]

    def block(self, key):
        """one of the nine, by its key — value_propositions, customer_segments…"""
        return _wrap(self._el.querySelector(".lc-bmc-block[data-block='" + key + "']"))
