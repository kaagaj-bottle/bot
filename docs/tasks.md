# Task Runner Recipes

This project uses [Task](https://taskfile.dev/) for managing various operations. If you haven't installed Task yet, please follow the [official installation guide](https://taskfile.dev/installation/).

## Available Recipes

Here's a list of available recipes and their purposes:

### Operations

- `task build`: Build package
- `task publish`: Publish package
- `task label`: Label game window screenshots
- `task label-ocr`: Label characters for OCR
- `task generate-labels`: Generate Python label definitions
- `task generate-client`: Generate API client code

## Usage Examples

1. To build and publish package to sandbox.com.np/static:
   ```
   task build publish
   ```

## Contributing

If you're adding new tasks, please update this documentation to reflect the changes.
