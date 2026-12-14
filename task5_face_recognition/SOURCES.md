# VisionID sources

YuNet and SFace come from [OpenCV Zoo](https://github.com/opencv/opencv_zoo) at revision `48b10fa505aeb51fbd127fc60a5c660040e823b7`. The MIT YuNet and Apache 2.0 SFace license files accompany the weights in `models/`.

The enrollment reference is the NASA Eileen Collins portrait distributed by [scikit-image](https://scikit-image.org/docs/0.25.x/api/skimage.data.html#skimage.data.astronaut), public domain. `sample_images/unknown_grace_hopper.jpg` is the public-domain U.S. Navy portrait distributed as [Matplotlib sample data](https://github.com/matplotlib/matplotlib/blob/v3.10.8/lib/matplotlib/mpl-data/sample_data/grace_hopper.jpg).

The threshold probe is a 72×72 downsample of the enrollment portrait, bilinearly restored to 512×512. Its measured SFace similarity is recorded in `sample_images/threshold_demo.json`; the side-by-side comparison is derived from that measurement.
