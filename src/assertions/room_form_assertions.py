"""Reusable assertions for a room form (the add form and the Edit dialog)."""

from playwright.sync_api import expect

from pages.components.room_form import RoomFormFields
from pages.models.room_form_model import Amenity, RoomForm


class RoomFormAssertions:
    """
    Web-first checks on the fields of a room form
    """

    def __init__(self, fields: RoomFormFields) -> None:
        self.fields: RoomFormFields = fields

    def has_values(self, expected: RoomForm) -> None:
        """
        Check that every field of the form shows the expected value
        """

        fields: RoomFormFields = self.fields
        expect(fields.number_input).to_have_value(expected.number)
        expect(fields.type_select).to_have_value(expected.type)
        expect(fields.price_input).to_have_value(expected.price)
        expect(fields.accessible_checkbox).to_be_checked(checked=expected.accessible)
        expect(fields.description_input).to_have_value(expected.description)
        expect(fields.max_guests_input).to_have_value(expected.max_guests)
        expect(fields.available_from_input).to_have_value(expected.available_from)
        expect(fields.available_to_input).to_have_value(expected.available_to)
        for amenity in Amenity:
            expect(fields.get_amenity_checkbox(amenity)).to_be_checked(
                checked=amenity in expected.amenities
            )
