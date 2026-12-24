# Cloud OCR API Setup — for the new 1696 document

If local Tesseract (Fraktur) proves too poor, you can use cloud OCR APIs to
re-OCR the page images. Two services with good support for Fraktur / historical
German:

## Google Cloud Vision

1. Go to https://cloud.google.com → console → "APIs & Services" → "Library" → search **Cloud Vision** → Enable.
2. Create a Service Account and download its JSON key.
3. Set environment variable:
   `export GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json`
4. Install the client:
   `pip install google-cloud-vision`
5. Usage (Python):
```python
from google.cloud import vision
client = vision.ImageAnnotatorClient()
with open('page.png','rb') as f:
    image = vision.Image(content=f.read())
response = client.document_text_detection(image=image)
print(response.full_text_annotation.text)
```

## Microsoft Azure Computer Vision

1. Go to https://azure.microsoft.com/en-us/services/cognitive-services/computer-vision/ → "Create" a Computer Vision resource.
2. Copy the endpoint URL and one of the two API keys.
3. Install the client:
   `pip install azure-cognitiveservices-vision-computervision`
4. Usage:
```python
from azure.cognitiveservices.vision.computervision import VisionServiceClient
from azure.cognitiveservices.vision.computervision.models import ImageOptions, ImageSize, OperationKind
client = VisionServiceClient(endpoint="https://YOUR-REGION.cognitiveservices.azure.com",
                              credential="<API KEY>")
options = ImageOptions(size=ImageSize.MAXIMUM)
resp = client.document_text_detection(Image=Image(path="page.png"), options=options, operationId="doc1", modelId="printed")
print(resp.text)
```

## Cost

Both charge per 1,000 images at standard quality — roughly $1–2 per 1,000 pages,
well under free tiers for a ~484-page project. Azure also offers a free 60-credit
tier; Google has a free monthly credit (usually ~500–1000 queries).

## Recommendation

Local Tesseract (Fraktur) + PSM 6 is already installed and free; it works "okay"
(~40–60% of pages readable). Cloud OCR may improve Fraktur handling but is
experimental for 17th-century German. Try local first, then cloud only on
the worst pages if you need better coverage.
