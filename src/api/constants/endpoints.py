"""Every Hotel app API path in one place, copied from the endpoint table in hotel_app/README.md."""


class Endpoints:
    """
    API paths relative to the base URL.

    Paths with a variable part are templates: fill them with
    `Endpoints.ROOM.format(id=room_id)`.
    """

    HEALTH: str = "/api/health"

    # auth
    LOGIN: str = "/api/auth/login"
    LOGOUT: str = "/api/auth/logout"
    ME: str = "/api/auth/me"

    # rooms
    ROOMS: str = "/api/rooms"
    ROOM: str = "/api/rooms/{id}"
    ROOM_BY_NUMBER: str = "/api/rooms/by-number/{number}"

    # public
    AVAILABILITY: str = "/api/availability"
    PUBLIC_BOOKING: str = "/api/public/bookings/{reference}"
    PUBLIC_BOOKING_CANCEL: str = "/api/public/bookings/{reference}/cancel"

    # bookings
    BOOKINGS: str = "/api/bookings"
    BOOKING: str = "/api/bookings/{id}"

    # users
    USERS: str = "/api/users"
    USER: str = "/api/users/{id}"

    # contact
    CONTACT: str = "/api/contact"
    CONTACT_MESSAGE: str = "/api/contact/{id}"
