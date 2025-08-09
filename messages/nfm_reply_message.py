from endpoint import (
    update_house_address as update_house_address_endpoint,
    update_apartment_address as update_apartment_address_endpoint,
    register_user as register_user_endpoint
)

async def nfm_reply_message(wa_id: str, response_json: dict, user_id: int):
    try:
        type_location = response_json.get("type_location", None)
        
        # Update Address
        if type_location == "house" or type_location == "business":
            tag_location = response_json.get("tag_location", "Nueva dirección")
            house_number = response_json.get("house_number", None)
            house_references = response_json.get("house_references", None)
            address_response = update_house_address_endpoint(user_id, tag_location, type_location, house_number, house_references)
            print("ADDRESS RESPONSE HOUSE", address_response)
            return address_response["address"]

        elif type_location == "apartment":
            tag_location = response_json.get("tag_location", None)
            apartment_name = response_json.get("apartment_name", None)
            apartment_number = response_json.get("apartment_number", None)
            apartment_references = response_json.get("apartment_references", None)
            address_response = update_apartment_address_endpoint(user_id, tag_location, type_location, apartment_name, apartment_number, apartment_references)
            print("ADDRESS RESPONSE APARTMENT", address_response)
            return address_response["address"]

        elif response_json.get("would_recommend", None):
            return response_json


        # Register User
        name = response_json.get("name", "")
        email = response_json.get("email", "")
        password = response_json.get("password", "")
        date_of_birth = response_json.get("date_of_birth", "")
        preferences = response_json.get("preferences", [])

        user_response = register_user_endpoint(name, email, password, wa_id, date_of_birth, preferences)
        
        return user_response
    except Exception as e:
        print("Error sending nfm reply message->", e)
        return False