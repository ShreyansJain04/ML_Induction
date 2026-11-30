# ML induction: AlexNet review, model selection and a U-Net

Work from my induction into the machine-learning group at IIT Gandhinagar.

| | |
|---|---|
| [AlexNet paper review (PDF)](Paper_Review_ImageNet_Classification_with_Deep_Convolutional_Neural_Networks_%282012%29.pdf) | A review of *ImageNet Classification with Deep Convolutional Neural Networks* (Krizhevsky et al., 2012). Also on the blog: [AlexNet, reviewed](https://shreyansjain04.github.io/blog/2023/alexnet-paper-review/) |
| [Model selection (PDF)](Model_Selection.pdf) | Notes on choosing and validating models |
| [`unet.7z`](unet.7z) + [Colab notebook](https://colab.research.google.com/drive/1lXez1hTkB5zIaFgRdCMWmXS8Df6EFadS?usp=sharing) | A U-Net for image segmentation, built from scratch. Blog: [U-Net from scratch](https://shreyansjain04.github.io/blog/2023/unet-from-scratch/) |

## Running the U-Net notebook

The notebook downloads its dataset from Kaggle, so it needs your API token:

1. On Kaggle, go to **Account → API → Create New API Token**; this downloads `kaggle.json`.
2. In Colab, upload `kaggle.json` to `/content` (the default folder in the file browser).
3. Run the notebook top to bottom.

---

<sub>More projects at <a href="https://shreyansjain04.github.io">shreyansjain04.github.io</a>.</sub>
