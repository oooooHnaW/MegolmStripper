from pathlib import Path
import base64
import cryptography

# Gets the path of the file containing the key
keyPath = input("File path: ")
keyPath = Path(keyPath)

# Passphrase needed to decrypt key and encrypt later on
password = input("Passphrase entered: ")
newPassword = input("New password if desired(leave blank if using old password): ")

# Gets all room wanted to be decrypted keys for
listOfRooms = {}
RoomID = "x"

while RoomID != "":
    RoomID = input("Desired RoomID(Leave blank if nothing else): ")
    if RoomID != "":
        listOfRooms[RoomID] = ""

# print(listOfRooms)

# Gets all line inside that key file
allLines = []
with open(keyPath, "r", encoding="utf-8") as f:
    for line in f:
        allLines.append(line.strip())

# Remove unnecessary headers
allLines.pop(0)
allLines.pop(-1)

fullString = "".join(allLines)

# Convert from base 64
decoded = base64.b64decode(fullString+"="*(-len(fullString)%4))

# print(decoded)