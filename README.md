# MegolmStripper

A simple utility I built myself to try solve the issue where in Element, you want to share your Megolm keys for one specific space/chat but you don't want to give that guy access to your other spaces.

## Purpose

As of December 2026, the Element client whenever exporting Megolm keys will export all your keys. This may result in certain circumstances where you want to share with the person only roomA. This software helps you filter out all other rooms and only keep the rooms you would like to share with said person by using the roomID.

## Features

- Room Megolm key filtering
- Encryption key swapping
- Supports HMAC checking to prevent tampering and file corruption.
- Supports Megolm Version 1 encryption (pbkdf2-hmac, AES, CTR)

## Requirements

- Python 3.12+ (Based on my own machine)
- cryptography - install via `pip install cryptography`. Licensed under Apache-2.0 or BSD-3-Clause.

## Instructions

### Exporting from Element(Client)

NOTE: Enter the full path with drive letter on the front for Windows machines or ~/ in front if on a Unix based machine. This will ensure that it will work all the time.

1. Click into the setting section(little gear icon on the bottom left) of your Element client.
2. Click into the encryption section and scroll to advanced.
3. Click Export keys and enter a passphrase to encrypt the keys.

### CLI tool

4. Run the program in the terminal either through VS Code or you can run it directly through the terminal with `python path/to/file` (or equivalent for your system).
5. Once into the program, the program will prompt for the path to the Megolm export keys.
6. It will prompt the passphrase and you must enter the passphrase you selected and entered in step 3.
7. It will then prompt you for another passphrase, leaving that input empty means it will use the same passphrase you set in the client.
8. It will prompt for the rooms you want the keys for, there are a few ways you may input it:
- Single input and keep on entering(RoomID + Enter)
- Single line inputs (RoomID1 RoomID2 RoomID3 + Enter) - RoomIDs must be separated with whitespace characters(spacebar)
- If you enter nothing, it will enter encryption password changing mode and keep all rooms and just swap out the password used for encrypting it.

Once done with your inputs just press enter.
9. The new file will be saved in the exports folder, you should send this version to other users.

### Importing into Element(Client)

10. Under the settings and encryption section, there is a button to import keys.
11. Select the .txt file that has been shared to you.
12. Enter the passphrase you set in step 7 or if you left that input empty, you should use the same passphrase set in step 3.

## Code auditing

The source code is provided in the repository, I have added comments as well so if you would like to audit the code to verify its safety, you are more than welcome to and it should be quite quick.

## How to contribute

I am a year 12 student therefore my schedule is quite unstable. However, I am perfectly happy for you to fork this repository and expand on it.

I am licensing this under AGPL-3.0. However, I would like to keep this open source and not open contributions because I would like to maintain my own vision for this project. If you have an idea or feature or bug report, please open issues rather than sending pull requests. Thank you!

## License
AGPL-3.0