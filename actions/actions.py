"""Custom actions for the Biryani Buddy restaurant assistant."""

from typing import Any, Dict, List, Text

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import AllSlotsReset

MENU: Dict[Text, List[Dict[Text, Any]]] = {
    "Starters": [
        {"name": "Chicken 65", "price": 240},
        {"name": "Paneer Tikka", "price": 260},
        {"name": "Mutton Seekh Kebab", "price": 320},
        {"name": "Onion Samosa (4 pcs)", "price": 90},
    ],
    "Main Course": [
        {"name": "Hyderabadi Chicken Dum Biryani", "price": 320},
        {"name": "Mutton Dum Biryani", "price": 420},
        {"name": "Veg Dum Biryani", "price": 260},
        {"name": "Butter Chicken", "price": 340},
        {"name": "Dal Tadka", "price": 190},
    ],
    "Desserts": [
        {"name": "Double Ka Meetha", "price": 140},
        {"name": "Qubani Ka Meetha", "price": 150},
        {"name": "Gulab Jamun (2 pcs)", "price": 90},
    ],
    "Drinks": [
        {"name": "Masala Chaas", "price": 70},
        {"name": "Sweet Lassi", "price": 110},
        {"name": "Fresh Lime Soda", "price": 90},
        {"name": "Irani Chai", "price": 60},
    ],
}

# Extra safety net in case the synonym mapper does not normalise the value.
ALIASES = {
    "starter": "Starters",
    "starters": "Starters",
    "appetizer": "Starters",
    "appetizers": "Starters",
    "snack": "Starters",
    "snacks": "Starters",
    "main": "Main Course",
    "mains": "Main Course",
    "main course": "Main Course",
    "biryani": "Main Course",
    "biryanis": "Main Course",
    "curry": "Main Course",
    "dessert": "Desserts",
    "desserts": "Desserts",
    "sweet": "Desserts",
    "sweets": "Desserts",
    "drink": "Drinks",
    "drinks": "Drinks",
    "beverage": "Drinks",
    "beverages": "Drinks",
    "juice": "Drinks",
}


def normalise(value: Text) -> Text:
    if not value:
        return ""
    if value in MENU:
        return value
    return ALIASES.get(value.strip().lower(), "")


class ActionShowDishes(Action):
    def name(self) -> Text:
        return "action_show_dishes"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        raw = next(tracker.get_latest_entity_values("category"), None) or tracker.get_slot(
            "category"
        )
        category = normalise(raw or "")

        if not category:
            dispatcher.utter_message(
                text=(
                    "I can show you Starters, Main Course, Desserts or Drinks. "
                    "Which one would you like?"
                )
            )
            return []

        lines = [f"• {d['name']} — ₹{d['price']}" for d in MENU[category]]
        dispatcher.utter_message(text=f"Our {category}:\n" + "\n".join(lines))
        return []


class ActionConfirmBooking(Action):
    def name(self) -> Text:
        return "action_confirm_booking"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        name = tracker.get_slot("booking_name")
        phone = tracker.get_slot("booking_phone")
        guests = tracker.get_slot("booking_guests")
        when = tracker.get_slot("booking_time")

        dispatcher.utter_message(
            text=(
                f"All set, {name}! 🎉\n"
                f"Table for {guests} on {when}.\n"
                f"We'll confirm on {phone}. See you soon at Biryani Buddy!"
            )
        )
        return [AllSlotsReset()]
