from db import users

# register
def register_user(name, password):

    if users.find_one({"name": name}):
        return False

    users.insert_one({
        "name": name,
        "password": password,
        "profile_completed":False
    })

    return True


# login
def login_user(name, password):

    user = users.find_one({
        "name": name,
        "password": password
    })

    return user is not None