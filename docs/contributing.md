## Contributing

### Labels

`labelme` tool is used to specify rectangles used by the bot.

`pip install labelme` to install the tool.

`labelme -o rr\assets\labels --nodata rr\assets\test_images` to start the tool.

### Sprites

To extract the sprites,

1. Take a screenshot from game.

   <img src="docs/in_game.png" alt="In game" width="200">

2. Use `python .\tools\collect_units.py <image_path>`

   <img src="docs/collect_units.png" alt="Collect Units" width="200">

3. Click on rectangle of units to get the sprite.
4. Rename png file and store it inside `rr\assets\units\<unit_name>\`

### Testing

Run `pytest` in the root directory of the project.

```sh
pytest
```

For coverage report run:

```
pytest --cov=rr.vision --cov-report=term-missing:skip-covered
```

`Note: Test cases have not been maintained since July 2025. Each change in code MUST still pass the old tests. When applicable, old test cases can be removed.`

### Publishing a new version

Use the tool `task build publish` to build and publish the package.
