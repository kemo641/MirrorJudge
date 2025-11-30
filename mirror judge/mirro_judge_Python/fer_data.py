import os
from typing import Tuple, Dict
import numpy as np
import tensorflow as tf

CLASS_NAMES = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
NUM_CLASSES = 7


def _parse_fer_pixels_np(pixel_str: bytes, image_size: int = 224) -> np.ndarray:
    s = pixel_str.decode('utf-8') if isinstance(pixel_str, (bytes, bytearray)) else str(pixel_str)
    arr = np.fromstring(s, dtype=np.float32, sep=' ')
    if arr.size != 48 * 48:
        # Robustness: pad/crop if malformed
        arr = np.pad(arr, (0, max(0, 48 * 48 - arr.size)), mode='edge')[:48 * 48]
    img = arr.reshape(48, 48)
    img = np.stack([img, img, img], axis=-1)  # to 3-ch
    img = tf.image.resize(img, (image_size, image_size), method='bilinear').numpy()
    img = (img / 127.5) - 1.0  # MobileNetV2 preprocess
    return img.astype(np.float32)


def _tf_parse_example(pixel_str: tf.Tensor, label: tf.Tensor, image_size: int, augment: bool):
    img = tf.numpy_function(lambda s: _parse_fer_pixels_np(s, image_size), [pixel_str], tf.float32)
    img.set_shape((image_size, image_size, 3))
    if augment:
        # Lightweight augmentations
        img = tf.image.random_flip_left_right(img)
    return img, tf.cast(label, tf.int32)


def _build_ds(pixels: tf.Tensor, labels: tf.Tensor, batch_size: int, image_size: int, shuffle: bool, augment: bool):
    ds = tf.data.Dataset.from_tensor_slices((pixels, labels))
    if shuffle:
        ds = ds.shuffle(4096, reshuffle_each_iteration=True)
    ds = ds.map(lambda p, l: _tf_parse_example(p, l, image_size, augment), num_parallel_calls=tf.data.AUTOTUNE)
    ds = ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return ds


def build_fer2013_datasets(csv_path: str,
                            batch_size: int = 64,
                            image_size: int = 224,
                            use_public_as_val: bool = True) -> Tuple[tf.data.Dataset, tf.data.Dataset, Dict[str, int]]:
    """Create tf.data datasets for FER-2013 from the Kaggle CSV.

    Args:
        csv_path: Path to fer2013.csv with columns [emotion, pixels, Usage].
        batch_size: Batch size.
        image_size: Target input size (e.g., 224 for MobileNetV2).
        use_public_as_val: If True, use PublicTest as validation; else split from Training.

    Returns:
        (train_ds, val_ds, info_dict)
    """
    import csv

    pixels_train, labels_train = [], []
    pixels_val, labels_val = [], []

    with open(csv_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            emotion = int(row['emotion'])
            pixels = row['pixels']
            usage = row.get('Usage', 'Training')
            if usage == 'Training':
                pixels_train.append(pixels)
                labels_train.append(emotion)
            elif usage == 'PublicTest' or not use_public_as_val:
                pixels_val.append(pixels)
                labels_val.append(emotion)
            # We ignore PrivateTest here for simplicity; can be used as holdout/test.

    train_pixels = tf.convert_to_tensor(pixels_train, dtype=tf.string)
    train_labels = tf.convert_to_tensor(labels_train, dtype=tf.int32)
    val_pixels = tf.convert_to_tensor(pixels_val, dtype=tf.string)
    val_labels = tf.convert_to_tensor(labels_val, dtype=tf.int32)

    train_ds = _build_ds(train_pixels, train_labels, batch_size, image_size, shuffle=True, augment=True)
    val_ds = _build_ds(val_pixels, val_labels, batch_size, image_size, shuffle=False, augment=False)

    info = {
        'num_train': len(labels_train),
        'num_val': len(labels_val),
        'num_classes': NUM_CLASSES,
        'image_size': image_size,
        'class_names': CLASS_NAMES,
    }
    return train_ds, val_ds, info
