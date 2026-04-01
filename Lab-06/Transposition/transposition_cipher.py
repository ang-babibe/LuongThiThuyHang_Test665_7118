class TranspositionCipher:
    def encrypt(self, text, key):
        if not isinstance(key, int) or key <= 0:
            raise ValueError("Key must be a positive integer.")
        if text is None:
            raise ValueError("Text is required.")

        columns = [""] * key
        for column in range(key):
            pointer = column
            while pointer < len(text):
                columns[column] += text[pointer]
                pointer += key
        return "".join(columns)

    def decrypt(self, text, key):
        if not isinstance(key, int) or key <= 0:
            raise ValueError("Key must be a positive integer.")
        if text is None:
            raise ValueError("Text is required.")
        if not text:
            return ""

        num_columns = -(-len(text) // key)
        num_rows = key
        num_shaded_boxes = (num_columns * num_rows) - len(text)

        plaintext = [""] * num_columns
        column = 0
        row = 0

        for symbol in text:
            plaintext[column] += symbol
            column += 1

            if column == num_columns or (column == num_columns - 1 and row >= num_rows - num_shaded_boxes):
                column = 0
                row += 1

        return "".join(plaintext)
