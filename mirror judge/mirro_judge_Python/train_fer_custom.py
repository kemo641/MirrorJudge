import os
import argparse
import json
import numpy as np
import tensorflow as tf

import config
from fer_data import build_fer2013_datasets, CLASS_NAMES, NUM_CLASSES


def _configure_gpu_acceleration():
    gpus = tf.config.list_physical_devices('GPU')
    if gpus:
        try:
            for gpu in gpus:
                tf.config.experimental.set_memory_growth(gpu, True)
        except Exception:
            pass
        try:
            from tensorflow.keras import mixed_precision
            mixed_precision.set_global_policy('mixed_float16')
        except Exception:
            pass
        try:
            tf.config.optimizer.set_jit(True)  # XLA JIT
        except Exception:
            pass
        try:
            tf.config.experimental.enable_tensor_float_32_execution(True)  # TF32 on Ampere+
        except Exception:
            pass


def build_compact_model(image_size: int = 224, num_classes: int = NUM_CLASSES, alpha: float = 0.5,
                        dropout: float = 0.2, base_trainable: bool = False) -> tf.keras.Model:
    """MobileNetV2-based compact classifier (<5M params).
    Frozen base by default; small dense head.
    """
    base = tf.keras.applications.MobileNetV2(
        input_shape=(image_size, image_size, 3),
        include_top=False,
        weights='imagenet',
        alpha=alpha
    )
    base.trainable = base_trainable

    inputs = tf.keras.Input(shape=(image_size, image_size, 3))
    x = inputs
    # Expect inputs already preprocessed to [-1, 1] by dataset
    x = base(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    if dropout and dropout > 0:
        x = tf.keras.layers.Dropout(dropout)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation='softmax', dtype='float32')(x)
    model = tf.keras.Model(inputs, outputs, name='fer_mobilenetv2_compact')
    return model


def set_finetune_layers(model: tf.keras.Model, unfreeze_at: int = 0):
    """Unfreeze last N layers of the base model for fine-tuning."""
    if unfreeze_at <= 0:
        return
    base = None
    for layer in model.layers:
        if isinstance(layer, tf.keras.Model) and layer.name.startswith('mobilenetv2'):
            base = layer
            break
    if base is None:
        return
    # Unfreeze last N layers of base
    for l in base.layers[-unfreeze_at:]:
        l.trainable = True


def main():
    parser = argparse.ArgumentParser(description='Train compact FER-2013 classifier (MobileNetV2).')
    parser.add_argument('--csv', type=str, required=True, help='Path to fer2013.csv')
    parser.add_argument('--batch', type=int, default=64)
    parser.add_argument('--image_size', type=int, default=224)
    parser.add_argument('--epochs', type=int, default=20)
    parser.add_argument('--alpha', type=float, default=0.5, help='MobileNetV2 width multiplier')
    parser.add_argument('--dropout', type=float, default=0.2)
    parser.add_argument('--unfreeze_last', type=int, default=0, help='Unfreeze last N layers for fine-tuning')
    parser.add_argument('--lr', type=float, default=3e-4)
    parser.add_argument('--model_out', type=str, default=config.CUSTOM_MODEL_PATH)
    args = parser.parse_args()

    _configure_gpu_acceleration()

    # Build datasets
    train_ds, val_ds, info = build_fer2013_datasets(
        csv_path=args.csv,
        batch_size=args.batch,
        image_size=args.image_size,
        use_public_as_val=True,
    )

    # Build model
    model = build_compact_model(
        image_size=args.image_size,
        num_classes=NUM_CLASSES,
        alpha=args.alpha,
        dropout=args.dropout,
        base_trainable=False
    )

    if args.unfreeze_last > 0:
        set_finetune_layers(model, args.unfreeze_last)

    # Compile
    opt = tf.keras.optimizers.Adam(learning_rate=args.lr)
    model.compile(optimizer=opt, loss='sparse_categorical_crossentropy', metrics=['accuracy'], steps_per_execution=50)

    # Callbacks
    os.makedirs(os.path.dirname(args.model_out), exist_ok=True)
    ckpt = tf.keras.callbacks.ModelCheckpoint(
        filepath=args.model_out,
        monitor='val_accuracy',
        mode='max',
        save_best_only=True,
        verbose=1
    )
    early = tf.keras.callbacks.EarlyStopping(monitor='val_accuracy', patience=5, restore_best_weights=True)
    reduce = tf.keras.callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=2, min_lr=1e-6)

    # Train
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=args.epochs,
        callbacks=[ckpt, early, reduce]
    )

    # Evaluate
    eval_res = model.evaluate(val_ds, verbose=0)
    print(json.dumps({'val_loss': float(eval_res[0]), 'val_accuracy': float(eval_res[1])}, indent=2))

    # Ensure final save
    try:
        model.save(args.model_out)
        print(f"Saved model to {args.model_out}")
    except Exception as e:
        print(f"Final save failed: {e}")


if __name__ == '__main__':
    main()
