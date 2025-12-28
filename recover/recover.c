// I received help understanding this assignment from ChatGPT, CS50 examples, and YouTube.
// I typed and ran everything myself to ensure I understood each part.

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define BLOCK_SIZE 512

int main(int argc, char *argv[])
{
    // Check command-line arguments
    if (argc != 2)
    {
        printf("Usage: ./recover card.raw\n");
        return 1;
    }

    // Open input file
    FILE *input = fopen(argv[1], "r");
    if (input == NULL)
    {
        printf("Could not open file.\n");
        return 1;
    }

    // Buffer to store 512-byte blocks
    uint8_t buffer[BLOCK_SIZE];

    // File pointer for JPEGs
    FILE *output = NULL;

    // Counter for JPEG filenames
    int file_count = 0;

    // Filename array (###.jpg + NUL → 8 chars)
    char filename[8];

    // Read memory card block by block
    while (fread(buffer, 1, BLOCK_SIZE, input) == BLOCK_SIZE)
    {
        // Check if start of a new JPEG
        if (buffer[0] == 0xff && buffer[1] == 0xd8 && buffer[2] == 0xff &&
            (buffer[3] & 0xf0) == 0xe0)
        {
            // If already writing a file, close it
            if (output != NULL)
            {
                fclose(output);
            }

            // Create new filename and open new JPEG
            sprintf(filename, "%03i.jpg", file_count++);
            output = fopen(filename, "w");
        }

        // If output file is open, write the block
        if (output != NULL)
        {
            fwrite(buffer, 1, BLOCK_SIZE, output);
        }
    }

    // Close any remaining file
    if (output != NULL)
    {
        fclose(output);
    }

    fclose(input);
    return 0;
}
