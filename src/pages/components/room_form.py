"""Room form component: the fields shared by the add form and the Edit dialog."""

from playwright.sync_api import Locator

from pages.models.room_form_model import RoomForm


class RoomFormFields:
    """
    The fields of a room form, found inside a root so the add form and the open dialog never mix
    """

    def __init__(self, root: Locator) -> None:
        self.root: Locator = root
        self.number_input: Locator = root.get_by_label("Number")
        self.type_select: Locator = root.get_by_label("Type")
        self.price_input: Locator = root.get_by_label("Price")
        self.accessible_checkbox: Locator = root.get_by_label("Accessible")
        self.description_input: Locator = root.get_by_label("Description")
        self.max_guests_input: Locator = root.get_by_label("Max guests")
        self.amenities_group: Locator = root.get_by_role("group", name="Amenities")
        self.amenity_checkboxes: Locator = self.amenities_group.get_by_role("checkbox")
        self.available_from_input: Locator = root.get_by_label("Available from")
        self.available_to_input: Locator = root.get_by_label("Available to")

    # actions

    def fill(self, form: RoomForm) -> None:
        """
        Set every field to the values of the form
        """

        self.number_input.fill(form.number)
        self.type_select.select_option(form.type)
        self.price_input.fill(form.price)
        self.accessible_checkbox.set_checked(form.accessible)
        self.description_input.fill(form.description)
        self.max_guests_input.fill(form.max_guests)
        for checkbox in self.amenity_checkboxes.all():
            checkbox.set_checked(False)
        for amenity in form.amenities:
            self.get_amenity_checkbox(amenity).check()
        self.available_from_input.fill(form.available_from)
        self.available_to_input.fill(form.available_to)

    # getters

    def get_amenity_checkbox(self, amenity: str) -> Locator:
        """
        Return the checkbox of this amenity
        """

        return self.amenities_group.get_by_role("checkbox", name=amenity, exact=True)
