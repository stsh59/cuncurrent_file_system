# Sample Files for Testing

This directory contains sample files that you can use to test the file upload and download functionality of the File Sharing and Messaging System.

## Files Included

1. **test_document.txt** - A simple text document for basic file transfer testing
2. **sample_code.py** - A Python script file to test code file transfers
3. **sample_data.json** - A JSON data file to test structured data transfers

## How to Use These Files

### Upload a Sample File

**Using CLI:**
```bash
> upload sample_files/test_document.txt
```

**Using GUI:**
1. Click "Upload File" button
2. Navigate to the `sample_files` folder
3. Select a file (e.g., `test_document.txt`)
4. Click Open

### Test Different File Types

Try uploading each type of file to verify the system handles different file formats:

```bash
> upload sample_files/test_document.txt
> upload sample_files/sample_code.py
> upload sample_files/sample_data.json
> list
```

### Download and Verify

After uploading, download the files and verify they transferred correctly:

```bash
> download test_document.txt
> download sample_code.py
> download sample_data.json
```

Then open the downloaded files to ensure they match the originals.

### Test with Your Own Files

Feel free to add your own files to test:
- Text documents (.txt, .md)
- Source code files (.py, .js, .java, etc.)
- Data files (.json, .xml, .csv)
- Images (.png, .jpg)
- Documents (.pdf - though they can't be previewed in terminal)

## Testing Scenarios

### Scenario 1: Basic Upload/Download
1. User A uploads `test_document.txt`
2. User B sees notification
3. User B downloads the file
4. Verify contents match

### Scenario 2: Multiple Files
1. Upload all three sample files
2. Use `list` command to see all files
3. Download each file one by one

### Scenario 3: Concurrent Operations
1. User A uploads `test_document.txt`
2. User B uploads `sample_code.py` at the same time
3. User C downloads both files
4. Verify no corruption occurred

### Scenario 4: Large File Test
1. Create a larger file (e.g., 10MB)
2. Upload and monitor progress bar
3. Download and verify integrity

## Creating Additional Test Files

### Create a Simple Text File
```bash
echo "This is my test file" > my_test.txt
```

### Create a Larger File (for performance testing)
```bash
# Create a 10MB file
dd if=/dev/zero of=large_test.dat bs=1024 count=10240
```

### Create Multiple Small Files
```bash
for i in {1..5}; do echo "Test file $i" > test_$i.txt; done
```

## Verifying File Integrity

After downloading, you can verify files match using checksums:

```bash
# Generate checksum before upload
md5 sample_files/test_document.txt

# Generate checksum after download
md5 test_document.txt

# They should match!
```

## Notes

- Files are stored on the server in `server/shared_files/` directory
- Filenames are sanitized to prevent security issues
- Progress bars show transfer status for larger files
- All file types are supported (binary and text)

Happy testing!

