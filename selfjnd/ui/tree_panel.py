"""Tree of the local data ("ListesP" in interface.md)."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHeaderView, QTreeWidget, QTreeWidgetItem

from selfjnd.model.parameters import KINDS, SCREEN, SESSION, USER
from selfjnd.ui.labels import KIND_LABELS, count_text

ID_ROLE = Qt.ItemDataRole.UserRole
NEW_ROLE = Qt.ItemDataRole.UserRole + 1  # (kind, parent id) on the + rows

def child_kind(kind):
    return KINDS[KINDS.index(kind) + 1]

class TreePanel(QTreeWidget):
    element_selected = Signal(int)
    creation_requested = Signal(str, object)  # kind, parent id or None

    def __init__(self, database):
        super().__init__()
        self._database = database
        self._are_actions_enabled = True
        self.setHeaderLabels(["Name", "Contents"])
        self.header().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.setExpandsOnDoubleClick(False)
        self.itemClicked.connect(self._on_click)
        self.currentItemChanged.connect(self._on_current_changed)

    # Filling

    def refresh(self, selected_id=None):
        """Read the data again, keeping the unrolled lists as they are."""
        expanded = {item.data(0, ID_ROLE) for item in self._items() if item.isExpanded()}
        selected_id = selected_id or self.selected_id()
        self.blockSignals(True)
        self.clear()
        self._fill(self.invisibleRootItem(), SCREEN, None)
        for item in self._items():
            item.setExpanded(item.data(0, ID_ROLE) in expanded)
        self._select(selected_id)
        self.blockSignals(False)

    def _fill(self, parent_item, kind, parent_id):
        for element in self._database.children(parent_id):
            item = QTreeWidgetItem(parent_item, [element.name, self._contents(element)])
            item.setData(0, ID_ROLE, element.id)
            if kind != SESSION:
                self._fill(item, child_kind(kind), element.id)
        new_item = QTreeWidgetItem(parent_item, [f"+ New {KIND_LABELS[kind].lower()}"])
        new_item.setData(0, NEW_ROLE, (kind, parent_id))
        new_item.setDisabled(not self._are_actions_enabled)

    def _contents(self, element):
        """Size of the sub-list and number of sessions at the end of the chain."""
        if element.kind == SESSION:
            return ""
        counts = self._database.count_descendants(element.id)
        sessions = count_text(SESSION, counts[SESSION])
        if element.kind == USER:
            return sessions
        below = child_kind(element.kind)
        return f"{count_text(below, counts[below])}, {sessions}"

    def _items(self):
        """Every row, at any depth."""
        pending = [self.topLevelItem(i) for i in range(self.topLevelItemCount())]
        while pending:
            item = pending.pop()
            pending.extend(item.child(i) for i in range(item.childCount()))
            yield item

    def _select(self, element_id):
        for item in self._items():
            if element_id is not None and item.data(0, ID_ROLE) == element_id:
                self.setCurrentItem(item)
                self._expand_parents(item)

    @staticmethod
    def _expand_parents(item):
        while item.parent():
            item = item.parent()
            item.setExpanded(True)

    # State

    def selected_id(self):
        item = self.currentItem()
        return item.data(0, ID_ROLE) if item else None

    def set_actions_enabled(self, enabled):
        self._are_actions_enabled = enabled
        for item in self._items():
            if item.data(0, NEW_ROLE):
                item.setDisabled(not enabled)

    # Interaction

    def _on_click(self, item):
        creation = item.data(0, NEW_ROLE)
        if creation is None:
            item.setExpanded(not item.isExpanded())
        elif self._are_actions_enabled:
            self.creation_requested.emit(*creation)

    def _on_current_changed(self, item, previous):
        if item and item.data(0, ID_ROLE) is not None:
            self.element_selected.emit(item.data(0, ID_ROLE))

    def keyPressEvent(self, event):
        is_enter = event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
        if is_enter and self.currentItem():
            self._on_click(self.currentItem())
        else:
            super().keyPressEvent(event)
