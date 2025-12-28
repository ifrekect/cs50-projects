// I received help understanding this assignment from ChatGPT, khan academy, CS50 examples, and
// YouTube. I typed and ran everything myself to ensure I understood each part.

#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "dictionary.h"

// Represents a node in the hash table
typedef struct node
{
    char word[LENGTH + 1];
    struct node *next;
} node;

// Number of buckets in hash table (adjustable for better performance)
const unsigned int N = 10000;

// Hash table (array of pointers to linked lists)
node *table[N];

// Word counter
unsigned int word_count = 0;

// Hash function prototype
unsigned int hash(const char *word);

// Loads dictionary into memory
bool load(const char *dictionary)
{
    // Open dictionary file
    FILE *file = fopen(dictionary, "r");
    if (file == NULL)
    {
        printf("Could not open %s.\n", dictionary);
        return false;
    }

    char word[LENGTH + 1];

    // Read each word in the dictionary
    while (fscanf(file, "%s", word) != EOF)
    {
        // Allocate memory for a new node
        node *new_node = malloc(sizeof(node));
        if (new_node == NULL)
        {
            fclose(file);
            return false;
        }

        // Copy word into node
        strcpy(new_node->word, word);

        // Hash word to obtain index
        unsigned int index = hash(word);

        // Insert node at the beginning of the linked list at table[index]
        new_node->next = table[index];
        table[index] = new_node;

        // Increment word count
        word_count++;
    }

    // Close dictionary
    fclose(file);
    return true;
}

// Returns true if word is in dictionary, false otherwise
bool check(const char *word)
{
    // Hash the word to find the correct bucket
    unsigned int index = hash(word);

    // Access the linked list at table[index]
    node *cursor = table[index];

    // Traverse linked list
    while (cursor != NULL)
    {
        // Case-insensitive string comparison
        if (strcasecmp(word, cursor->word) == 0)
        {
            return true;
        }
        cursor = cursor->next;
    }

    return false;
}

// Hashes word to a number
unsigned int hash(const char *word)
{
    // Simple hash using djb2 algorithm by Dan Bernstein
    unsigned long hash = 5381;
    int c;

    while ((c = *word++))
    {
        hash = ((hash << 5) + hash) + tolower(c); // hash * 33 + c
    }

    return hash % N;
}

// Returns number of words in dictionary
unsigned int size(void)
{
    return word_count;
}

// Unloads dictionary from memory, freeing all nodes
bool unload(void)
{
    // Loop through each bucket in hash table
    for (int i = 0; i < N; i++)
    {
        node *cursor = table[i];

        // Free each node in linked list
        while (cursor != NULL)
        {
            node *temp = cursor;
            cursor = cursor->next;
            free(temp);
        }
    }

    return true;
}
