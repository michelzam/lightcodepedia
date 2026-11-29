@component(icon="👤")
class Persona(Block):
    """👤 Who the product serves — an empathy map: name, role, goal, frustrations, a quote; says, thinks, does, feels."""
    kept_in = Attr(str, column="save")      # the learner's file it is read from, and 💾 kept in
    source  = Attr("Form")                  # the form whose fields it reads, when it has no fence of its own — or a list of personas, with pick
    pick    = Attr(str)                     # the name of the row it shows when its source is a list of personas
    master  = Attr("Datagrid")              # the list of personas whose picked row it shows

    @source.getter
    def source(self):
        return _lc_ref(self, "data-bind")

    @property
    def data(self):
        return _lc_doc_data(self)
