The application is divided into several modules, each of which is responsible for a specific aspect of the bot's operation. The modules are as follows:

### actions

The actions module contains predefined sets of actions that can be executed in the game. These actions are defined but not executed until explicitly called.

### assets

The assets module contains resources used by the bot during operation.

- `dungeon_modifiers`: Images of various modifiers.
- `labels`: Contains the labels JSON file generated using `labelme`.
- `ocr_models`: Contains train images for ocr and trained models.
- `ranks`: Contains contours of in game rank shapes for cards.
- `ranks60x60`: Contains contours of in game rank shapes for cards of size 60X60 pxiels.
- `templates`: Contains images used for object detection using hashes.
- `test_images`: Contains images used for testing vision modules.
- `unit_masks`: Contains images used for model `get_ranks_border_masks` in `rr/vision/ranks.py`.
- `units`: Contains images of various cards cropped from screenshots in game.
- `units50x50`: Contains transparent PNG images of various cards.

### controls

- `shortcuts_web.py`: Provides utility functions to simulate web browser clicks and interactions.

The code in this directory is essential for managing the core behaviors and responses of the bot.

### tools

The tools module contains various scripts useful during the development process.

### window

The window module contains functions related to manipulating web browser windows. For example, finding, moving, resizing window.

### vision

The vision module deals with image processing and computer vision tasks related to the game environment. In almost all cases it takes an image as an argument and returns the extracted information.

`low priority will update later if necessary`
