import argparse
from PyPDF2 import PdfReader, PdfWriter
import sys

def main():
    parser = argparse.ArgumentParser(description='Add password protection to PDF files using PyPDF2')
    parser.add_argument('input_pdf', help='Path to the input PDF file')
    parser.add_argument('output_pdf', help='Path to the output protected PDF file')
    parser.add_argument('password', help='Password to protect the PDF')

    args = parser.parse_args()

    try:
        # Open the input PDF
        reader = PdfReader(args.input_pdf)

        # Check if PDF is encrypted already
        if reader.is_encrypted:
            print("Error: The input PDF is already encrypted.")
            sys.exit(1)

        # Create a PDF writer object
        writer = PdfWriter()

        # Add all pages from the reader to the writer
        for page in reader.pages:
            writer.add_page(page)

        # Encrypt the PDF with the provided password
        writer.encrypt(args.password)

        # Write the encrypted PDF to the output file
        with open(args.output_pdf, 'wb') as output_file:
            writer.write(output_file)

        print(f"PDF protected successfully. Password-protected file saved as '{args.output_pdf}'")

    except FileNotFoundError:
        print(f"Error: Input file '{args.input_pdf}' not found. Please check the file path.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: An unexpected error occurred - {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
