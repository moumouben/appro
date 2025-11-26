def show_page(self, index):
    """Switch to a page and update navigation button states"""
    # Update stacked widget
    self.stacked_widget.setCurrentIndex(index)

    # Update all navigation buttons - uncheck all, then check the active one
    for btn_index, btn in self.nav_buttons.items():
        btn.setChecked(btn_index == index)
