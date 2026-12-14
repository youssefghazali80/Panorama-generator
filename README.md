# Panorama Generator

A Python computer-vision project demonstrating panorama construction from overlapping photographs. It explores both manually selected correspondences and automatic SIFT-based matching, using NumPy for geometric calculations and OpenCV for image processing and visualization.

## Results

These are the existing example outputs included with the project.

### Manual correspondence: three-image panorama

![Example panorama built from images A, B and C](Panorama%20ABC.png)

### Automatic feature matching: Fuji panorama

![Example panorama generated using automatic feature matching](final%20Panorama_Task%203.png)

## Methods

| Script | Approach |
| --- | --- |
| [task_02.py](task_02.py) | Estimates a projective transformation from preselected point correspondences, evaluates alignment residuals, warps images into a shared frame and combines the images. |
| [task_03.py](task_03.py) | Detects SIFT features, matches descriptors, estimates homographies using a custom RANSAC routine and stitches the images into a panorama. |

## Repository layout

| Path | Description |
| --- | --- |
| `data/A.png`, `data/B.png`, `data/C.png` | Input photographs for the manual correspondence exercise. |
| `data/Fuji_1.png` to `data/Fuji_3.png` | Input photographs for automatic panorama construction. |
| `Panorama AB.png`, `Panorama ABC.png` | Example manual stitching results. |
| `final Panorama_Task 3.png` | Example automatic stitching result. |
| [Sheet09.pdf](Sheet09.pdf) | Original exercise specification. |
| [tests/](tests/) | Synthetic homography regression checks. |

## Setup

Python 3 and a graphical desktop session are required for the OpenCV image-display windows.

~~~bash
git clone https://github.com/youssefghazali80/Panorama-generator.git
cd Panorama-generator
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell (instead of source):
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
~~~

Use `opencv-python` rather than the headless distribution for the interactive examples.

Run manual stitching:

~~~bash
python task_02.py
~~~

Run automatic stitching:

~~~bash
python task_03.py
~~~

Press a key in the displayed OpenCV windows to advance through the results. Both scripts resolve their default input photographs relative to their own location and report a missing or unreadable image.

Task 2 also supports `--a`, `--b` and `--c` image arguments, but its current hard-coded correspondences are specific to the bundled images. To use different photographs, update the corresponding point arrays (or adapt the point-picker helper). Task 3 currently uses the bundled Fuji inputs.

## Tests

~~~bash
python -m unittest discover -s tests -v
~~~

The tests check the manual homography estimator using synthetic correspondences; they do not open image windows.

## Limitations

The examples use a fixed-size stitching canvas and simple overlap handling. They do not currently implement full exposure compensation, advanced blending or a general-purpose automatic panorama pipeline for arbitrary inputs.
