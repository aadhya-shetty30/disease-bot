from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import json
import os

# Path to your JSON file
JSON_PATH = os.path.join(os.path.dirname(__file__), "disease_symptom.json")

# Load disease-symptom data once
with open(JSON_PATH, "r") as f:
    DISEASE_DATA = json.load(f)


class ActionCheckDisease(Action):
    def name(self) -> Text:
        return "action_check_disease"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        symptoms = tracker.get_slot("symptom")
        if not symptoms:
            dispatcher.utter_message(text="Please tell me your symptoms.")
            return []

        if isinstance(symptoms, str):
            symptoms = [symptoms]

        possible_diseases = []
        for disease, disease_info in DISEASE_DATA.items():
            if any(symptom.lower() in [s.lower() for s in disease_info["symptoms"]] for symptom in symptoms):
                possible_diseases.append(disease)

        if possible_diseases:
            # Save possible diseases to slot for follow-up
            return [
                {"event": "slot", "name": "possible_diseases", "value": possible_diseases},
                {"event": "slot", "name": "disease", "value": possible_diseases[0]}
            ] + dispatcher.utter_message(
                text=f"Based on your symptoms, possible diseases are: {', '.join(possible_diseases)}.\nDo you want more information about this disease?"
            )

        dispatcher.utter_message(text="Sorry, I could not find any matching disease.")
        return []


class ActionDiseaseInfo(Action):
    def name(self) -> Text:
        return "action_disease_info"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        disease = tracker.get_slot("disease")
        info_type = tracker.get_slot("info_type")  # e.g., symptoms, treatment, prevention

        if not disease:
            dispatcher.utter_message(text="Please tell me the disease you want information about.")
            return []

        disease_info = DISEASE_DATA.get(disease.lower())
        if not disease_info:
            dispatcher.utter_message(text=f"Sorry, I don't have information about {disease}.")
            return []

        # If user asked about a specific info_type
        if info_type and info_type.lower() in disease_info:
            dispatcher.utter_message(text=f"{info_type.capitalize()} of {disease}: {', '.join(disease_info[info_type.lower()])}")
        else:
            # Provide general information
            info_texts = []
            for key, value in disease_info.items():
                info_texts.append(f"{key.capitalize()}: {', '.join(value)}")
            dispatcher.utter_message(text=f"Information about {disease}:\n" + "\n".join(info_texts))

        return []
