# """
# Experiment 12
# MedicalNet ResNet-18 Controlled Fine-Tuning
# RMS-only sMRI cohort
# 5x4 Nested Cross-Validation

# Controlled comparison against Experiment 11:
# - Same 119-subject RMS-only cohort
# - Same nested CV assignments
# - Same MRI tensors
# - Same batch size
# - Same loss
# - Same optimizer family
# - Same epoch-selection procedure

# Only the MedicalNet training strategy changes:
# - Experiment 11: frozen MedicalNet encoder + trainable classifier
# - Experiment 12: freeze conv1/layer1/layer2
#                  fine-tune layer3/layer4
#                  train a new classification head

# Official pretrained checkpoint:
# MedicalNet/pretrain/resnet_18_23dataset.pth

# The MedicalNet segmentation head (conv_seg) is excluded.
# A classification head is added:
# AdaptiveAvgPool3d -> Linear(512, 1)

# Outer test folds remain completely untouched.
# Exactly one OOF prediction is generated per subject.
# """

# from pathlib import Path
# import copy
# import json
# import random
# import warnings

# import numpy as np
# import pandas as pd

# import torch
# import torch.nn as nn
# from torch.utils.data import Dataset, DataLoader

# from sklearn.metrics import (
#     roc_auc_score,
#     accuracy_score,
#     balanced_accuracy_score,
#     precision_score,
#     recall_score,
#     f1_score,
# )

# # ---------------------------------------------------------------------
# # PATHS
# # ---------------------------------------------------------------------

# PROJECT_ROOT = Path(__file__).resolve().parents[2]

# PROCESSED_ROOT = PROJECT_ROOT / "processed_data" / "smri"
# DATASET_ROOT = PROCESSED_ROOT / "dataset"

# CNN_ROOT = PROCESSED_ROOT / "cnn_dataset"
# IMAGE_ROOT = CNN_ROOT / "images"

# EXP_ROOT = CNN_ROOT / "experiments" / "exp12_medicalnet_finetune"
# CV_ROOT = EXP_ROOT / "cross_validation"
# TRAIN_ROOT = EXP_ROOT / "training_full_5x4"

# MANIFEST_PATH = DATASET_ROOT / "smri_subject_manifest_labeled.csv"

# # Reuse the exact RMS-only nested CV assignments from Experiment 06.
# ASSIGNMENTS_PATH = (
#     CNN_ROOT
#     / "experiments"
#     / "exp06_rms_cnn_aal"
#     / "cross_validation"
#     / "nested_cv_assignments.csv"
# )

# MEDICALNET_ROOT = PROJECT_ROOT / "MedicalNet"

# CHECKPOINT_PATH = (
#     MEDICALNET_ROOT
#     / "pretrain"
#     / "resnet_18_23dataset.pth"
# )

# # ---------------------------------------------------------------------
# # EXPERIMENT CONFIGURATION
# # ---------------------------------------------------------------------

# SEED = 42

# N_OUTER_FOLDS = 5
# N_INNER_FOLDS = 4

# BATCH_SIZE = 2

# MAX_EPOCHS = 30
# EARLY_STOPPING_PATIENCE = 10

# LEARNING_RATE = 1e-4
# WEIGHT_DECAY = 1e-4

# # Controlled fine-tuning:
# # Freeze early representation.
# # Fine-tune deeper representation + classifier.
# FREEZE_EARLY_LAYERS = True

# # MedicalNet ResNet-18:
# # conv1
# # layer1
# # layer2
# # layer3
# # layer4
# #
# # Trainable:
# # layer3
# # layer4
# # classifier

# DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# # ---------------------------------------------------------------------
# # REPRODUCIBILITY
# # ---------------------------------------------------------------------

# def set_seed(seed: int):
#     seed = int(seed)

#     random.seed(seed)
#     np.random.seed(seed)

#     torch.manual_seed(seed)

#     if torch.cuda.is_available():
#         torch.cuda.manual_seed(seed)
#         torch.cuda.manual_seed_all(seed)

#     # Deterministic behavior for reproducibility.
#     torch.backends.cudnn.deterministic = True
#     torch.backends.cudnn.benchmark = False


# # ---------------------------------------------------------------------
# # DATASET
# # ---------------------------------------------------------------------

# class SMRIDataset(Dataset):
#     """
#     Loads existing .npy MRI tensors.

#     Expected shape:
#         (1, 95, 117, 99)

#     Stored files:
#         processed_data/smri/cnn_dataset/images/Axxxxxxxx.npy
#     """

#     def __init__(self, dataframe: pd.DataFrame):
#         self.df = dataframe.reset_index(drop=True)

#     def __len__(self):
#         return len(self.df)

#     def __getitem__(self, idx):

#         row = self.df.iloc[idx]

#         subject_id = str(row["subject_id"])
#         label = float(row["label"])

#         image_path = IMAGE_ROOT / f"{subject_id}.npy"

#         if not image_path.exists():
#             raise FileNotFoundError(
#                 f"Missing CNN tensor for {subject_id}: {image_path}"
#             )

#         volume = np.load(image_path)

#         volume = np.asarray(volume, dtype=np.float32)

#         if volume.shape != (1, 95, 117, 99):
#             raise ValueError(
#                 f"{subject_id}: expected tensor shape "
#                 f"(1,95,117,99), got {volume.shape}"
#             )

#         if not np.isfinite(volume).all():
#             raise ValueError(
#                 f"{subject_id}: tensor contains non-finite values"
#             )

#         tensor = torch.from_numpy(volume)

#         target = torch.tensor(
#             [label],
#             dtype=torch.float32
#         )

#         return tensor, target, subject_id


# # ---------------------------------------------------------------------
# # MEDICALNET IMPORT
# # ---------------------------------------------------------------------

# def import_medicalnet():

#     import sys

#     medicalnet_root_str = str(MEDICALNET_ROOT)

#     if medicalnet_root_str not in sys.path:
#         sys.path.insert(0, medicalnet_root_str)

#     from models.resnet import resnet18

#     return resnet18


# # ---------------------------------------------------------------------
# # MEDICALNET CLASSIFICATION MODEL
# # ---------------------------------------------------------------------

# class MedicalNetFineTuneClassifier(nn.Module):

#     def __init__(self):

#         super().__init__()

#         resnet18 = import_medicalnet()

#         # MedicalNet ResNet-18.
#         #
#         # The constructor arguments define the expected input
#         # dimensions but do not replace our actual tensor shape.
#         self.backbone = resnet18(
#             sample_input_D=95,
#             sample_input_H=117,
#             sample_input_W=99,
#             num_seg_classes=1,
#             shortcut_type="A",
#             no_cuda=False,
#         )

#         # Load official pretrained encoder.
#         self._load_pretrained_encoder()

#         # Remove segmentation output from the learning path.
#         #
#         # We deliberately do not use:
#         #     self.backbone.conv_seg
#         #
#         # Instead:
#         #     layer4 -> global average pooling -> classifier
#         self.global_pool = nn.AdaptiveAvgPool3d(1)

#         self.classifier = nn.Linear(512, 1)

#         # Controlled fine-tuning:
#         # Freeze early MedicalNet layers.
#         if FREEZE_EARLY_LAYERS:
#             self._freeze_early_layers()

#     def _load_pretrained_encoder(self):

#         if not CHECKPOINT_PATH.exists():
#             raise FileNotFoundError(
#                 f"MedicalNet checkpoint not found:\n"
#                 f"{CHECKPOINT_PATH}"
#             )

#         checkpoint = torch.load(
#             CHECKPOINT_PATH,
#             map_location="cpu",
#         )

#         if "state_dict" not in checkpoint:
#             raise KeyError(
#                 "Expected checkpoint dictionary containing "
#                 "'state_dict'."
#             )

#         pretrained_state = checkpoint["state_dict"]

#         model_state = self.backbone.state_dict()

#         compatible = {}

#         for key, value in pretrained_state.items():

#             clean_key = key

#             if clean_key.startswith("module."):
#                 clean_key = clean_key[len("module."):]

#             # Do not load segmentation head.
#             if clean_key.startswith("conv_seg"):
#                 continue

#             if clean_key in model_state:
#                 if model_state[clean_key].shape == value.shape:
#                     compatible[clean_key] = value

#         result = self.backbone.load_state_dict(
#             compatible,
#             strict=False,
#         )

#         print(
#             f"MedicalNet pretrained tensors loaded: "
#             f"{len(compatible)}"
#         )

#         print(
#             f"Missing keys after filtered load: "
#             f"{len(result.missing_keys)}"
#         )

#         print(
#             f"Unexpected keys after filtered load: "
#             f"{len(result.unexpected_keys)}"
#         )

#         # The only intentional missing part should be conv_seg,
#         # because it is excluded from classification.
#         unexpected_non_seg = [
#             key
#             for key in result.missing_keys
#             if not key.startswith("conv_seg")
#         ]

#         if unexpected_non_seg:
#             raise RuntimeError(
#                 "Unexpected missing MedicalNet encoder keys:\n"
#                 + "\n".join(unexpected_non_seg)
#             )

#     def _freeze_early_layers(self):

#         for param in self.backbone.conv1.parameters():
#             param.requires_grad = False

#         for param in self.backbone.layer1.parameters():
#             param.requires_grad = False

#         for param in self.backbone.layer2.parameters():
#             param.requires_grad = False

#         # layer3 and layer4 remain trainable.

#     def forward(self, x):

#         # MedicalNet forward path, explicitly excluding conv_seg.

#         x = self.backbone.conv1(x)

#         if hasattr(self.backbone, "bn1"):
#             x = self.backbone.bn1(x)

#         x = self.backbone.relu(x)

#         if hasattr(self.backbone, "maxpool"):
#             x = self.backbone.maxpool(x)

#         x = self.backbone.layer1(x)
#         x = self.backbone.layer2(x)
#         x = self.backbone.layer3(x)
#         x = self.backbone.layer4(x)

#         x = self.global_pool(x)

#         x = torch.flatten(x, 1)

#         x = self.classifier(x)

#         return x


# # ---------------------------------------------------------------------
# # MODEL INFORMATION
# # ---------------------------------------------------------------------

# def print_model_information(model):

#     total_params = sum(
#         p.numel()
#         for p in model.parameters()
#     )

#     trainable_params = sum(
#         p.numel()
#         for p in model.parameters()
#         if p.requires_grad
#     )

#     frozen_params = total_params - trainable_params

#     print()
#     print("=" * 70)
#     print("MODEL INFORMATION")
#     print("=" * 70)

#     print(f"Total parameters:      {total_params:,}")
#     print(f"Trainable parameters:  {trainable_params:,}")
#     print(f"Frozen parameters:     {frozen_params:,}")

#     print()
#     print("Trainable parameter groups:")

#     for name, param in model.named_parameters():

#         if param.requires_grad:
#             print(
#                 f"  TRAINABLE: {name} "
#                 f"({param.numel():,})"
#             )

#     print("=" * 70)


# # ---------------------------------------------------------------------
# # TRAINING
# # ---------------------------------------------------------------------

# def train_one_epoch(
#     model,
#     loader,
#     optimizer,
#     criterion,
# ):

#     model.train()

#     running_loss = 0.0
#     n_samples = 0

#     all_labels = []
#     all_probs = []

#     for volumes, labels, _ in loader:

#         volumes = volumes.to(
#             DEVICE,
#             non_blocking=True,
#         )

#         labels = labels.to(
#             DEVICE,
#             non_blocking=True,
#         )

#         optimizer.zero_grad(set_to_none=True)

#         logits = model(volumes)

#         loss = criterion(
#             logits,
#             labels,
#         )

#         loss.backward()

#         optimizer.step()

#         batch_size = volumes.size(0)

#         running_loss += (
#             loss.item() * batch_size
#         )

#         n_samples += batch_size

#         probs = torch.sigmoid(logits)

#         all_labels.extend(
#             labels.detach()
#             .cpu()
#             .numpy()
#             .reshape(-1)
#             .tolist()
#         )

#         all_probs.extend(
#             probs.detach()
#             .cpu()
#             .numpy()
#             .reshape(-1)
#             .tolist()
#         )

#     epoch_loss = (
#         running_loss / n_samples
#         if n_samples > 0
#         else float("nan")
#     )

#     if len(set(all_labels)) >= 2:
#         epoch_auc = roc_auc_score(
#             all_labels,
#             all_probs,
#         )
#     else:
#         epoch_auc = float("nan")

#     return epoch_loss, epoch_auc


# # ---------------------------------------------------------------------
# # VALIDATION
# # ---------------------------------------------------------------------

# @torch.no_grad()
# def evaluate(
#     model,
#     loader,
#     criterion,
# ):

#     model.eval()

#     running_loss = 0.0
#     n_samples = 0

#     all_labels = []
#     all_probs = []

#     for volumes, labels, _ in loader:

#         volumes = volumes.to(
#             DEVICE,
#             non_blocking=True,
#         )

#         labels = labels.to(
#             DEVICE,
#             non_blocking=True,
#         )

#         logits = model(volumes)

#         loss = criterion(
#             logits,
#             labels,
#         )

#         batch_size = volumes.size(0)

#         running_loss += (
#             loss.item() * batch_size
#         )

#         n_samples += batch_size

#         probs = torch.sigmoid(logits)

#         all_labels.extend(
#             labels.detach()
#             .cpu()
#             .numpy()
#             .reshape(-1)
#             .tolist()
#         )

#         all_probs.extend(
#             probs.detach()
#             .cpu()
#             .numpy()
#             .reshape(-1)
#             .tolist()
#         )

#     epoch_loss = (
#         running_loss / n_samples
#         if n_samples > 0
#         else float("nan")
#     )

#     if len(set(all_labels)) >= 2:
#         epoch_auc = roc_auc_score(
#             all_labels,
#             all_probs,
#         )
#     else:
#         epoch_auc = float("nan")

#     return (
#         epoch_loss,
#         epoch_auc,
#         np.asarray(all_labels),
#         np.asarray(all_probs),
#     )


# # ---------------------------------------------------------------------
# # SINGLE TRAINING RUN
# # ---------------------------------------------------------------------

# def fit_model(
#     train_df,
#     val_df,
#     seed,
#     max_epochs,
# ):

#     set_seed(seed)

#     model = MedicalNetFineTuneClassifier()
#     model = model.to(DEVICE)

#     train_dataset = SMRIDataset(train_df)

#     train_loader = DataLoader(
#         train_dataset,
#         batch_size=BATCH_SIZE,
#         shuffle=True,
#         num_workers=0,
#         pin_memory=torch.cuda.is_available(),
#     )

#     if len(val_df) > 0:

#         val_dataset = SMRIDataset(val_df)

#         val_loader = DataLoader(
#             val_dataset,
#             batch_size=BATCH_SIZE,
#             shuffle=False,
#             num_workers=0,
#             pin_memory=torch.cuda.is_available(),
#         )

#     else:
#         val_loader = None

#     # Same unweighted BCE loss as Experiment 11.
#     criterion = nn.BCEWithLogitsLoss()

#     # One optimizer over trainable parameters only.
#     trainable_parameters = [
#         p
#         for p in model.parameters()
#         if p.requires_grad
#     ]

#     optimizer = torch.optim.AdamW(
#         trainable_parameters,
#         lr=LEARNING_RATE,
#         weight_decay=WEIGHT_DECAY,
#     )

#     scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
#         optimizer,
#         mode="max",
#         factor=0.5,
#         patience=4,
#     )

#     best_state = None
#     best_epoch = 1
#     best_val_auc = -np.inf

#     epochs_without_improvement = 0

#     history = []

#     for epoch in range(1, max_epochs + 1):

#         train_loss, train_auc = train_one_epoch(
#             model,
#             train_loader,
#             optimizer,
#             criterion,
#         )

#         if val_loader is not None:

#             val_loss, val_auc, _, _ = evaluate(
#                 model,
#                 val_loader,
#                 criterion,
#             )

#             scheduler.step(val_auc)

#         else:

#             val_loss = float("nan")
#             val_auc = float("nan")

#         current_lr = optimizer.param_groups[0]["lr"]

#         history.append(
#             {
#                 "epoch": epoch,
#                 "train_loss": train_loss,
#                 "train_auc": train_auc,
#                 "val_loss": val_loss,
#                 "val_auc": val_auc,
#                 "learning_rate": current_lr,
#             }
#         )

#         print(
#             f"    Epoch {epoch:02d} | "
#             f"train_loss={train_loss:.6f} | "
#             f"train_auc={train_auc:.6f} | "
#             f"val_loss={val_loss:.6f} | "
#             f"val_auc={val_auc:.6f} | "
#             f"lr={current_lr:.2e}"
#         )

#         if (
#             val_loader is not None
#             and np.isfinite(val_auc)
#             and val_auc > best_val_auc
#         ):

#             best_val_auc = val_auc
#             best_epoch = epoch

#             best_state = copy.deepcopy(
#                 model.state_dict()
#             )

#             epochs_without_improvement = 0

#         else:

#             epochs_without_improvement += 1

#         if (
#             val_loader is not None
#             and epochs_without_improvement
#             >= EARLY_STOPPING_PATIENCE
#         ):

#             print(
#                 f"    Early stopping at epoch {epoch}"
#             )

#             break

#     # Restore best validation model.
#     if best_state is not None:
#         model.load_state_dict(best_state)

#     return (
#         model,
#         best_epoch,
#         best_val_auc,
#         pd.DataFrame(history),
#     )


# # ---------------------------------------------------------------------
# # PREPARE DATA
# # ---------------------------------------------------------------------

# def load_and_validate_manifest():

#     manifest = pd.read_csv(
#         MANIFEST_PATH
#     )

#     required_columns = {
#         "subject_id",
#         "label",
#         "acquisition_source",
#         "mni_volume",
#     }

#     missing = (
#         required_columns
#         - set(manifest.columns)
#     )

#     if missing:
#         raise ValueError(
#             f"Manifest missing columns: {sorted(missing)}"
#         )

#     manifest["subject_id"] = (
#         manifest["subject_id"]
#         .astype(str)
#     )

#     manifest["label"] = (
#         manifest["label"]
#         .astype(int)
#     )

#     # Exact RMS-only cohort.
#     rms = manifest[
#         manifest["acquisition_source"]
#         .astype(str)
#         .str.upper()
#         .eq("RMS")
#     ].copy()

#     rms = rms[
#         rms["label"].isin([0, 1])
#     ].copy()

#     rms = (
#         rms
#         .drop_duplicates("subject_id")
#         .reset_index(drop=True)
#     )

#     # Strict expected cohort.
#     if len(rms) != 119:
#         raise ValueError(
#             f"Expected 119 RMS subjects, found {len(rms)}"
#         )

#     class_counts = (
#         rms["label"]
#         .value_counts()
#         .sort_index()
#         .to_dict()
#     )

#     if class_counts != {0: 40, 1: 79}:
#         raise ValueError(
#             f"Expected class counts {{0:40, 1:79}}, "
#             f"found {class_counts}"
#         )

#     # Every subject must have an existing CNN tensor.
#     missing_images = []

#     for subject_id in rms["subject_id"]:

#         path = IMAGE_ROOT / f"{subject_id}.npy"

#         if not path.exists():
#             missing_images.append(subject_id)

#     if missing_images:

#         raise FileNotFoundError(
#             "Missing .npy tensors:\n"
#             + "\n".join(missing_images)
#         )

#     print(
#         f"RMS subjects: {len(rms)}"
#     )

#     print(
#         f"Controls: {(rms['label'] == 0).sum()}"
#     )

#     print(
#         f"Schizophrenia: {(rms['label'] == 1).sum()}"
#     )

#     return rms


# # ---------------------------------------------------------------------
# # LOAD NESTED CV ASSIGNMENTS
# # ---------------------------------------------------------------------

# def load_assignments(rms_df):

#     assignments = pd.read_csv(
#         ASSIGNMENTS_PATH
#     )

#     required = {
#         "subject_id",
#         "label",
#         "outer_fold",
#         "inner_fold",
#         "role",
#     }

#     missing = (
#         required
#         - set(assignments.columns)
#     )

#     if missing:
#         raise ValueError(
#             f"Nested assignment file missing: {sorted(missing)}"
#         )

#     assignments["subject_id"] = (
#         assignments["subject_id"]
#         .astype(str)
#     )

#     assignments["label"] = (
#         assignments["label"]
#         .astype(int)
#     )

#     # Only RMS subjects.
#     rms_ids = set(
#         rms_df["subject_id"]
#     )

#     assignments = assignments[
#         assignments["subject_id"]
#         .isin(rms_ids)
#     ].copy()

#     assignments = assignments.reset_index(
#         drop=True
#     )

#     # Expected structure from Experiment 06:
#     #
#     # 119 subjects
#     # x 5 outer folds
#     # x 4 inner folds
#     # = 2380 rows
#     expected_rows = (
#         len(rms_df)
#         * N_OUTER_FOLDS
#         * N_INNER_FOLDS
#     )

#     if len(assignments) != expected_rows:

#         raise ValueError(
#             f"Expected {expected_rows} assignment rows, "
#             f"found {len(assignments)}"
#         )

#     return assignments


# # ---------------------------------------------------------------------
# # DATAFRAME HELPERS
# # ---------------------------------------------------------------------

# def subset_by_ids(df, ids):

#     ids = set(
#         str(x)
#         for x in ids
#     )

#     result = df[
#         df["subject_id"].isin(ids)
#     ].copy()

#     return result.reset_index(
#         drop=True
#     )


# # ---------------------------------------------------------------------
# # OUTER EVALUATION
# # ---------------------------------------------------------------------

# def evaluate_outer_fold(
#     model,
#     outer_test_df,
# ):

#     criterion = nn.BCEWithLogitsLoss()

#     dataset = SMRIDataset(
#         outer_test_df
#     )

#     loader = DataLoader(
#         dataset,
#         batch_size=BATCH_SIZE,
#         shuffle=False,
#         num_workers=0,
#         pin_memory=torch.cuda.is_available(),
#     )

#     loss, auc, labels, probs = evaluate(
#         model,
#         loader,
#         criterion,
#     )

#     subject_ids = (
#         outer_test_df["subject_id"]
#         .astype(str)
#         .tolist()
#     )

#     result = pd.DataFrame(
#         {
#             "subject_id": subject_ids,
#             "label": labels.astype(int),
#             "probability": probs.astype(float),
#         }
#     )

#     return loss, auc, result


# # ---------------------------------------------------------------------
# # MAIN
# # ---------------------------------------------------------------------

# def main():

#     warnings.filterwarnings(
#         "ignore",
#         category=FutureWarning,
#     )

#     set_seed(SEED)

#     TRAIN_ROOT.mkdir(
#         parents=True,
#         exist_ok=True,
#     )

#     print("=" * 80)
#     print("EXPERIMENT 12")
#     print("MEDICALNET CONTROLLED FINE-TUNING")
#     print("=" * 80)

#     print(f"Project root:       {PROJECT_ROOT}")
#     print(f"Device:             {DEVICE}")
#     print(f"Checkpoint:         {CHECKPOINT_PATH}")
#     print(f"Batch size:         {BATCH_SIZE}")
#     print(f"Max epochs:         {MAX_EPOCHS}")
#     print(f"Learning rate:      {LEARNING_RATE}")
#     print(f"Weight decay:       {WEIGHT_DECAY}")

#     if torch.cuda.is_available():
#         print(
#             f"GPU:                "
#             f"{torch.cuda.get_device_name(0)}"
#         )

#     # ---------------------------------------------------------------
#     # Validate checkpoint.
#     # ---------------------------------------------------------------

#     if not CHECKPOINT_PATH.exists():
#         raise FileNotFoundError(
#             f"Missing MedicalNet checkpoint:\n"
#             f"{CHECKPOINT_PATH}"
#         )

#     # ---------------------------------------------------------------
#     # Load RMS cohort.
#     # ---------------------------------------------------------------

#     rms_df = load_and_validate_manifest()

#     # ---------------------------------------------------------------
#     # Load exact nested CV assignments.
#     # ---------------------------------------------------------------

#     assignments = load_assignments(
#         rms_df
#     )

#     print(
#         f"Nested assignment rows: "
#         f"{len(assignments)}"
#     )

#     # ---------------------------------------------------------------
#     # Save configuration.
#     # ---------------------------------------------------------------

#     config = {
#         "experiment": "Experiment 12",
#         "description": (
#             "MedicalNet ResNet-18 controlled fine-tuning"
#         ),
#         "seed": SEED,
#         "n_subjects": len(rms_df),
#         "controls": int(
#             (rms_df["label"] == 0).sum()
#         ),
#         "schizophrenia": int(
#             (rms_df["label"] == 1).sum()
#         ),
#         "outer_folds": N_OUTER_FOLDS,
#         "inner_folds": N_INNER_FOLDS,
#         "batch_size": BATCH_SIZE,
#         "max_epochs": MAX_EPOCHS,
#         "early_stopping_patience": EARLY_STOPPING_PATIENCE,
#         "learning_rate": LEARNING_RATE,
#         "weight_decay": WEIGHT_DECAY,
#         "loss": "BCEWithLogitsLoss",
#         "frozen_layers": [
#             "conv1",
#             "layer1",
#             "layer2",
#         ],
#         "trainable_layers": [
#             "layer3",
#             "layer4",
#             "classifier",
#         ],
#         "checkpoint": str(
#             CHECKPOINT_PATH
#         ),
#         "image_shape": [
#             1,
#             95,
#             117,
#             99,
#         ],
#     }

#     with open(
#         TRAIN_ROOT / "experiment_config.json",
#         "w",
#         encoding="utf-8",
#     ) as f:

#         json.dump(
#             config,
#             f,
#             indent=2,
#         )

#     # ---------------------------------------------------------------
#     # Model sanity check.
#     # ---------------------------------------------------------------

#     print()
#     print("=" * 80)
#     print("SANITY CHECK")
#     print("=" * 80)

#     sanity_model = MedicalNetFineTuneClassifier()
#     sanity_model = sanity_model.to(DEVICE)

#     print_model_information(
#         sanity_model
#     )

#     dummy = torch.randn(
#         2,
#         1,
#         95,
#         117,
#         99,
#         device=DEVICE,
#     )

#     with torch.no_grad():

#         dummy_logits = sanity_model(
#             dummy
#         )

#         dummy_probs = torch.sigmoid(
#             dummy_logits
#         )

#     print(
#         f"Dummy input shape:   "
#         f"{tuple(dummy.shape)}"
#     )

#     print(
#         f"Dummy output shape:  "
#         f"{tuple(dummy_logits.shape)}"
#     )

#     print(
#         f"Dummy probability:    "
#         f"{dummy_probs.min().item():.6f} - "
#         f"{dummy_probs.max().item():.6f}"
#     )

#     del sanity_model
#     del dummy
#     del dummy_logits
#     del dummy_probs

#     if torch.cuda.is_available():
#         torch.cuda.empty_cache()

#     # ---------------------------------------------------------------
#     # Nested CV.
#     # ---------------------------------------------------------------

#     outer_results = []
#     inner_results = []
#     oof_results = []

#     for outer_fold in range(
#         1,
#         N_OUTER_FOLDS + 1,
#     ):

#         print()
#         print("=" * 80)
#         print(
#             f"OUTER FOLD {outer_fold}/{N_OUTER_FOLDS}"
#         )
#         print("=" * 80)

#         outer_assignment = assignments[
#             assignments["outer_fold"]
#             == outer_fold
#         ].copy()

#         outer_test_ids = set(
#             outer_assignment[
#                 outer_assignment["role"]
#                 == "OUTER_TEST"
#             ]["subject_id"]
#             .astype(str)
#         )

#         outer_train_ids = set(
#             rms_df["subject_id"].astype(str)
#         ) - outer_test_ids

#         outer_train_df = subset_by_ids(
#             rms_df,
#             outer_train_ids,
#         )

#         outer_test_df = subset_by_ids(
#             rms_df,
#             outer_test_ids,
#         )

#         print(
#             f"Outer train: {len(outer_train_df)}"
#         )

#         print(
#             f"Outer test:  {len(outer_test_df)}"
#         )

#         # -----------------------------------------------------------
#         # Inner CV epoch selection.
#         # -----------------------------------------------------------

#         selected_epochs = []
#         fold_inner_records = []

#         for inner_fold in range(
#             1,
#             N_INNER_FOLDS + 1,
#         ):

#             print()
#             print(
#                 f"  INNER FOLD "
#                 f"{inner_fold}/{N_INNER_FOLDS}"
#             )

#             inner_assignment = outer_assignment[
#                 outer_assignment["inner_fold"]
#                 == inner_fold
#             ]

#             inner_train_ids = set(
#                 inner_assignment[
#                     inner_assignment["role"]
#                     == "INNER_TRAIN"
#                 ]["subject_id"]
#                 .astype(str)
#             )

#             inner_val_ids = set(
#                 inner_assignment[
#                     inner_assignment["role"]
#                     == "INNER_VALIDATION"
#                 ]["subject_id"]
#                 .astype(str)
#             )

#             inner_train_df = subset_by_ids(
#                 rms_df,
#                 inner_train_ids,
#             )

#             inner_val_df = subset_by_ids(
#                 rms_df,
#                 inner_val_ids,
#             )

#             print(
#                 f"    Inner train: "
#                 f"{len(inner_train_df)}"
#             )

#             print(
#                 f"    Inner validation: "
#                 f"{len(inner_val_df)}"
#             )

#             seed = (
#                 SEED
#                 + outer_fold * 100
#                 + inner_fold
#             )

#             (
#                 model,
#                 best_epoch,
#                 best_val_auc,
#                 history,
#             ) = fit_model(
#                 inner_train_df,
#                 inner_val_df,
#                 seed=seed,
#                 max_epochs=MAX_EPOCHS,
#             )

#             selected_epochs.append(
#                 int(best_epoch)
#             )

#             fold_inner_records.append(
#                 {
#                     "outer_fold": outer_fold,
#                     "inner_fold": inner_fold,
#                     "best_epoch": int(
#                         best_epoch
#                     ),
#                     "best_validation_auc": float(
#                         best_val_auc
#                     ),
#                 }
#             )

#             history_path = (
#                 TRAIN_ROOT
#                 / f"outer_fold_{outer_fold}"
#                 / f"inner_fold_{inner_fold}"
#                 / "history.csv"
#             )

#             history_path.parent.mkdir(
#                 parents=True,
#                 exist_ok=True,
#             )

#             history.to_csv(
#                 history_path,
#                 index=False,
#             )

#             # Free memory.
#             del model

#             if torch.cuda.is_available():
#                 torch.cuda.empty_cache()

#         # -----------------------------------------------------------
#         # Robust epoch selection.
#         # Median of four inner-fold best epochs.
#         # -----------------------------------------------------------

#         selected_epoch = int(
#             np.median(
#                 selected_epochs
#             )
#         )

#         print()
#         print(
#             f"  Inner selected epochs: "
#             f"{selected_epochs}"
#         )

#         print(
#             f"  Median selected epoch: "
#             f"{selected_epoch}"
#         )

#         inner_results.extend(
#             fold_inner_records
#         )

#         # -----------------------------------------------------------
#         # Train final model on COMPLETE outer-training set.
#         #
#         # No outer test samples are used.
#         # No validation set is used here because the epoch count
#         # has already been selected inside the inner CV.
#         # -----------------------------------------------------------

#         print()
#         print(
#             "  Training final outer model..."
#         )

#         (
#             outer_model,
#             _,
#             _,
#             outer_history,
#         ) = fit_model(
#             outer_train_df,
#             pd.DataFrame(
#                 columns=rms_df.columns
#             ),
#             seed=SEED + outer_fold,
#             max_epochs=selected_epoch,
#         )

#         outer_history_path = (
#             TRAIN_ROOT
#             / f"outer_fold_{outer_fold}"
#             / "outer_training_history.csv"
#         )

#         outer_history.to_csv(
#             outer_history_path,
#             index=False,
#         )

#         # -----------------------------------------------------------
#         # Evaluate ONLY on outer test.
#         # -----------------------------------------------------------

#         outer_test_loss, outer_auc, outer_predictions = (
#             evaluate_outer_fold(
#                 outer_model,
#                 outer_test_df,
#             )
#         )

#         print()
#         print(
#             f"  OUTER TEST AUC: "
#             f"{outer_auc:.6f}"
#         )

#         print(
#             f"  OUTER TEST LOSS: "
#             f"{outer_test_loss:.6f}"
#         )

#         outer_results.append(
#             {
#                 "outer_fold": outer_fold,
#                 "outer_train_size": len(
#                     outer_train_df
#                 ),
#                 "outer_test_size": len(
#                     outer_test_df
#                 ),
#                 "selected_epoch": selected_epoch,
#                 "inner_epochs": ",".join(
#                     str(x)
#                     for x in selected_epochs
#                 ),
#                 "outer_auc": float(
#                     outer_auc
#                 ),
#                 "outer_loss": float(
#                     outer_test_loss
#                 ),
#             }
#         )

#         outer_predictions[
#             "outer_fold"
#         ] = outer_fold

#         outer_predictions[
#             "selected_epoch"
#         ] = selected_epoch

#         oof_results.append(
#             outer_predictions
#         )

#         # Save fold predictions.
#         fold_prediction_path = (
#             TRAIN_ROOT
#             / f"outer_fold_{outer_fold}"
#             / "outer_test_predictions.csv"
#         )

#         outer_predictions.to_csv(
#             fold_prediction_path,
#             index=False,
#         )

#         del outer_model

#         if torch.cuda.is_available():
#             torch.cuda.empty_cache()

#     # -----------------------------------------------------------------
#     # FINAL OOF RESULTS
#     # -----------------------------------------------------------------

#     outer_df = pd.DataFrame(
#         outer_results
#     )

#     inner_df = pd.DataFrame(
#         inner_results
#     )

#     oof_df = pd.concat(
#         oof_results,
#         ignore_index=True,
#     )

#     outer_auc_values = (
#         outer_df["outer_auc"]
#         .astype(float)
#         .to_numpy()
#     )

#     mean_fold_auc = float(
#         np.mean(
#             outer_auc_values
#         )
#     )

#     fold_auc_sd = float(
#         np.std(
#             outer_auc_values,
#             ddof=0,
#         )
#     )

#     # -----------------------------------------------------------------
#     # OOF INTEGRITY
#     # -----------------------------------------------------------------

#     if len(oof_df) != len(rms_df):

#         raise RuntimeError(
#             f"Expected {len(rms_df)} OOF rows, "
#             f"found {len(oof_df)}"
#         )

#     duplicate_count = int(
#         oof_df["subject_id"]
#         .duplicated()
#         .sum()
#     )

#     if duplicate_count != 0:

#         raise RuntimeError(
#             f"OOF duplicate subjects: "
#             f"{duplicate_count}"
#         )

#     unique_oof = (
#         oof_df["subject_id"]
#         .nunique()
#     )

#     if unique_oof != len(rms_df):

#         raise RuntimeError(
#             f"Expected {len(rms_df)} unique OOF subjects, "
#             f"found {unique_oof}"
#         )

#     # Check every expected subject appears exactly once.
#     expected_ids = set(
#         rms_df["subject_id"]
#         .astype(str)
#     )

#     actual_ids = set(
#         oof_df["subject_id"]
#         .astype(str)
#     )

#     if expected_ids != actual_ids:

#         missing = sorted(
#             expected_ids - actual_ids
#         )

#         extra = sorted(
#             actual_ids - expected_ids
#         )

#         raise RuntimeError(
#             "OOF subject mismatch.\n"
#             f"Missing: {missing}\n"
#             f"Extra: {extra}"
#         )

#     # -----------------------------------------------------------------
#     # OOF METRICS
#     # -----------------------------------------------------------------

#     y_true = (
#         oof_df["label"]
#         .astype(int)
#         .to_numpy()
#     )

#     y_prob = (
#         oof_df["probability"]
#         .astype(float)
#         .to_numpy()
#     )

#     y_pred = (
#         y_prob >= 0.5
#     ).astype(int)

#     oof_auc = float(
#         roc_auc_score(
#             y_true,
#             y_prob,
#         )
#     )

#     accuracy = float(
#         accuracy_score(
#             y_true,
#             y_pred,
#         )
#     )

#     balanced_accuracy = float(
#         balanced_accuracy_score(
#             y_true,
#             y_pred,
#         )
#     )

#     precision = float(
#         precision_score(
#             y_true,
#             y_pred,
#             zero_division=0,
#         )
#     )

#     sensitivity = float(
#         recall_score(
#             y_true,
#             y_pred,
#             zero_division=0,
#         )
#     )

#     specificity = float(
#         recall_score(
#             y_true,
#             y_pred,
#             pos_label=0,
#             zero_division=0,
#         )
#     )

#     f1 = float(
#         f1_score(
#             y_true,
#             y_pred,
#             zero_division=0,
#         )
#     )

#     tn = int(
#         ((y_true == 0) & (y_pred == 0)).sum()
#     )

#     fp = int(
#         ((y_true == 0) & (y_pred == 1)).sum()
#     )

#     fn = int(
#         ((y_true == 1) & (y_pred == 0)).sum()
#     )

#     tp = int(
#         ((y_true == 1) & (y_pred == 1)).sum()
#     )

#     # -----------------------------------------------------------------
#     # SAVE OUTPUTS
#     # -----------------------------------------------------------------

#     outer_df.to_csv(
#         TRAIN_ROOT / "outer_fold_results.csv",
#         index=False,
#     )

#     inner_df.to_csv(
#         TRAIN_ROOT / "inner_fold_epoch_selection.csv",
#         index=False,
#     )

#     oof_df.to_csv(
#         TRAIN_ROOT / "oof_predictions.csv",
#         index=False,
#     )

#     summary = {
#         "experiment": "Experiment 12",
#         "description": (
#             "MedicalNet ResNet-18 controlled fine-tuning"
#         ),
#         "subjects": int(len(rms_df)),
#         "controls": int(
#             (rms_df["label"] == 0).sum()
#         ),
#         "schizophrenia": int(
#             (rms_df["label"] == 1).sum()
#         ),
#         "outer_auc_values": [
#             float(x)
#             for x in outer_auc_values
#         ],
#         "mean_fold_auc": mean_fold_auc,
#         "fold_auc_population_sd": fold_auc_sd,
#         "oof_roc_auc": oof_auc,
#         "oof_accuracy": accuracy,
#         "oof_balanced_accuracy": balanced_accuracy,
#         "oof_precision": precision,
#         "oof_sensitivity": sensitivity,
#         "oof_specificity": specificity,
#         "oof_f1": f1,
#         "confusion_matrix": {
#             "TN": tn,
#             "FP": fp,
#             "FN": fn,
#             "TP": tp,
#         },
#         "oof_rows": int(len(oof_df)),
#         "oof_unique_subjects": int(unique_oof),
#         "oof_duplicate_subjects": duplicate_count,
#         "oof_integrity": "PASS",
#     }

#     with open(
#         TRAIN_ROOT / "final_summary.json",
#         "w",
#         encoding="utf-8",
#     ) as f:

#         json.dump(
#             summary,
#             f,
#             indent=2,
#         )

#     # -----------------------------------------------------------------
#     # FINAL REPORT
#     # -----------------------------------------------------------------

#     report_lines = []

#     report_lines.append(
#         "=" * 80
#     )

#     report_lines.append(
#         "EXPERIMENT 12 COMPLETE"
#     )

#     report_lines.append(
#         "=" * 80
#     )

#     report_lines.append(
#         f"RMS subjects: {len(rms_df)}"
#     )

#     report_lines.append(
#         "Class distribution: "
#         f"Control={int((rms_df['label'] == 0).sum())}, "
#         f"Schizophrenia={int((rms_df['label'] == 1).sum())}"
#     )

#     report_lines.append(
#         ""
#     )

#     report_lines.append(
#         "MedicalNet fine-tuning:"
#     )

#     report_lines.append(
#         "  Frozen: conv1, layer1, layer2"
#     )

#     report_lines.append(
#         "  Trainable: layer3, layer4, classifier"
#     )

#     report_lines.append(
#         ""
#     )

#     report_lines.append(
#         "Outer fold AUCs: "
#         + str(
#             [
#                 round(x, 6)
#                 for x in outer_auc_values
#             ]
#         )
#     )

#     report_lines.append(
#         f"Mean fold AUC: {mean_fold_auc:.6f}"
#     )

#     report_lines.append(
#         f"Fold AUC population SD: {fold_auc_sd:.6f}"
#     )

#     report_lines.append(
#         f"OOF ROC-AUC: {oof_auc:.6f}"
#     )

#     report_lines.append(
#         f"OOF Accuracy: {accuracy:.6f}"
#     )

#     report_lines.append(
#         f"OOF Balanced Accuracy: "
#         f"{balanced_accuracy:.6f}"
#     )

#     report_lines.append(
#         f"OOF Precision: {precision:.6f}"
#     )

#     report_lines.append(
#         f"OOF Sensitivity: {sensitivity:.6f}"
#     )

#     report_lines.append(
#         f"OOF Specificity: {specificity:.6f}"
#     )

#     report_lines.append(
#         f"OOF F1: {f1:.6f}"
#     )

#     report_lines.append(
#         ""
#     )

#     report_lines.append(
#         "Confusion Matrix:"
#     )

#     report_lines.append(
#         f"  TN={tn}, FP={fp}, FN={fn}, TP={tp}"
#     )

#     report_lines.append(
#         ""
#     )

#     report_lines.append(
#         f"OOF rows: {len(oof_df)}"
#     )

#     report_lines.append(
#         f"OOF unique subjects: {unique_oof}"
#     )

#     report_lines.append(
#         f"OOF duplicate subjects: {duplicate_count}"
#     )

#     report_lines.append(
#         "OOF integrity: PASS"
#     )

#     report_lines.append(
#         ""
#     )

#     report_lines.append(
#         "Selected epochs by outer fold:"
#     )

#     report_lines.append(
#         str(
#             outer_df[
#                 [
#                     "outer_fold",
#                     "selected_epoch",
#                     "inner_epochs",
#                 ]
#             ].to_dict(
#                 orient="records"
#             )
#         )
#     )

#     report_lines.append(
#         "=" * 80
#     )

#     with open(
#         TRAIN_ROOT / "final_report.txt",
#         "w",
#         encoding="utf-8",
#     ) as f:

#         f.write(
#             "\n".join(report_lines)
#         )

#     # -----------------------------------------------------------------
#     # CONSOLE SUMMARY
#     # -----------------------------------------------------------------

#     print()
#     print("=" * 80)
#     print("EXPERIMENT 12 COMPLETE")
#     print("=" * 80)

#     print(
#         f"Outer fold AUCs: "
#         f"{[round(x, 6) for x in outer_auc_values]}"
#     )

#     print(
#         f"Mean fold AUC: "
#         f"{mean_fold_auc:.6f}"
#     )

#     print(
#         f"Fold AUC population SD: "
#         f"{fold_auc_sd:.6f}"
#     )

#     print(
#         f"OOF ROC-AUC: "
#         f"{oof_auc:.6f}"
#     )

#     print(
#         f"OOF Accuracy: "
#         f"{accuracy:.6f}"
#     )

#     print(
#         f"OOF Balanced Accuracy: "
#         f"{balanced_accuracy:.6f}"
#     )

#     print(
#         f"OOF Precision: "
#         f"{precision:.6f}"
#     )

#     print(
#         f"OOF Sensitivity: "
#         f"{sensitivity:.6f}"
#     )

#     print(
#         f"OOF Specificity: "
#         f"{specificity:.6f}"
#     )

#     print(
#         f"OOF F1: "
#         f"{f1:.6f}"
#     )

#     print(
#         f"OOF rows: {len(oof_df)}"
#     )

#     print(
#         f"OOF unique subjects: {unique_oof}"
#     )

#     print(
#         f"OOF duplicate subjects: {duplicate_count}"
#     )

#     print(
#         "OOF integrity: PASS"
#     )

#     print()
#     print(
#         f"Results saved to:\n{TRAIN_ROOT}"
#     )

#     print("=" * 80)


# if __name__ == "__main__":
#     main()



"""
Experiment 12
MedicalNet ResNet-18 Controlled Fine-Tuning
RMS-only sMRI cohort
5x4 Nested Cross-Validation

Controlled comparison against Experiment 11:
- Same 119-subject RMS-only cohort
- Same nested CV assignments
- Same MRI tensors
- Same batch size
- Same loss
- Same optimizer family
- Same learning rate
- Same weight decay
- Same scheduler
- Same early-stopping patience
- Same epoch-selection procedure

Only the MedicalNet training strategy changes:

Experiment 11:
    Frozen MedicalNet encoder
    Trainable classification head

Experiment 12:
    Freeze conv1/layer1/layer2
    Fine-tune layer3/layer4
    Train a new classification head

Official pretrained checkpoint:
    MedicalNet/pretrain/resnet_18_23dataset.pth

The MedicalNet segmentation head (conv_seg) is excluded.

Classification head:
    AdaptiveAvgPool3d -> Linear(512, 1)

Outer test folds remain completely untouched.

Exactly one OOF prediction is generated per subject.

IMPORTANT:
    - Existing CNN tensors are NOT modified.
    - Existing preprocessing outputs are NOT modified.
    - Existing nested CV assignments are NOT modified.
    - Existing experiment outputs are overwritten only within:
        processed_data/smri/cnn_dataset/experiments/exp12_medicalnet_finetune/
"""


from pathlib import Path
import copy
import json
import random
import warnings

import numpy as np
import pandas as pd

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

from sklearn.metrics import (
    roc_auc_score,
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)


# ---------------------------------------------------------------------
# PATHS
# ---------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_ROOT = (
    PROJECT_ROOT
    / "processed_data"
    / "smri"
)

DATASET_ROOT = (
    PROCESSED_ROOT
    / "dataset"
)

CNN_ROOT = (
    PROCESSED_ROOT
    / "cnn_dataset"
)

IMAGE_ROOT = (
    CNN_ROOT
    / "images"
)

EXP_ROOT = (
    CNN_ROOT
    / "experiments"
    / "exp12_medicalnet_finetune"
)

CV_ROOT = (
    EXP_ROOT
    / "cross_validation"
)

TRAIN_ROOT = (
    EXP_ROOT
    / "training_full_5x4"
)

MANIFEST_PATH = (
    DATASET_ROOT
    / "smri_subject_manifest_labeled.csv"
)

# Reuse the exact existing nested CV assignments.
ASSIGNMENTS_PATH = (
    CNN_ROOT
    / "experiments"
    / "exp06_rms_cnn_aal"
    / "cross_validation"
    / "nested_cv_assignments.csv"
)

MEDICALNET_ROOT = (
    PROJECT_ROOT
    / "MedicalNet"
)

CHECKPOINT_PATH = (
    MEDICALNET_ROOT
    / "pretrain"
    / "resnet_18_23dataset.pth"
)


# ---------------------------------------------------------------------
# EXPERIMENT CONFIGURATION
# ---------------------------------------------------------------------

SEED = 42

N_SUBJECTS = 119
N_CONTROLS = 40
N_SCHIZOPHRENIA = 79

N_OUTER_FOLDS = 5
N_INNER_FOLDS = 4

BATCH_SIZE = 2

MAX_EPOCHS = 30

# Match Experiment 11.
EARLY_STOPPING_PATIENCE = 7

# Match Experiment 11.
LEARNING_RATE = 1e-3

# Match Experiment 11.
WEIGHT_DECAY = 1e-4

# Same scheduler structure.
SCHEDULER_FACTOR = 0.5
SCHEDULER_PATIENCE = 4

# Controlled fine-tuning.
FREEZE_EARLY_LAYERS = True

# Expected existing CNN tensor.
EXPECTED_IMAGE_SHAPE = (
    1,
    95,
    117,
    99,
)

# MedicalNet input spatial dimensions.
INPUT_D = 95
INPUT_H = 117
INPUT_W = 99

DEVICE = torch.device(
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)


# ---------------------------------------------------------------------
# REPRODUCIBILITY
# ---------------------------------------------------------------------

def set_seed(seed: int):
    """
    Set deterministic random seeds.
    """

    seed = int(seed)

    random.seed(seed)
    np.random.seed(seed)

    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)

    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


set_seed(SEED)


# ---------------------------------------------------------------------
# DATASET
# ---------------------------------------------------------------------

class SMRIDataset(Dataset):
    """
    Loads the existing RMS CNN tensors.

    Expected shape:
        (1, 95, 117, 99)

    Stored files:
        processed_data/smri/cnn_dataset/images/Axxxxxxxx.npy
    """

    def __init__(
        self,
        dataframe: pd.DataFrame,
    ):

        self.df = (
            dataframe
            .reset_index(drop=True)
            .copy()
        )

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):

        row = self.df.iloc[idx]

        subject_id = str(
            row["subject_id"]
        )

        label = float(
            row["label"]
        )

        image_path = (
            IMAGE_ROOT
            / f"{subject_id}.npy"
        )

        if not image_path.exists():
            raise FileNotFoundError(
                f"Missing CNN tensor for {subject_id}:\n"
                f"{image_path}"
            )

        volume = np.load(
            image_path
        )

        volume = np.asarray(
            volume,
            dtype=np.float32,
        )

        if volume.shape != EXPECTED_IMAGE_SHAPE:
            raise ValueError(
                f"{subject_id}: expected tensor shape "
                f"{EXPECTED_IMAGE_SHAPE}, "
                f"got {volume.shape}"
            )

        if not np.isfinite(volume).all():
            raise ValueError(
                f"{subject_id}: tensor contains "
                f"non-finite values"
            )

        tensor = torch.from_numpy(
            volume
        )

        target = torch.tensor(
            [label],
            dtype=torch.float32,
        )

        return (
            tensor,
            target,
            subject_id,
        )


# ---------------------------------------------------------------------
# MEDICALNET IMPORT
# ---------------------------------------------------------------------

def import_medicalnet():

    import sys

    medicalnet_root_str = str(
        MEDICALNET_ROOT
    )

    if medicalnet_root_str not in sys.path:
        sys.path.insert(
            0,
            medicalnet_root_str,
        )

    from models.resnet import resnet18

    return resnet18


# ---------------------------------------------------------------------
# MEDICALNET CLASSIFICATION MODEL
# ---------------------------------------------------------------------

class MedicalNetFineTuneClassifier(
    nn.Module
):

    def __init__(self):

        super().__init__()

        resnet18 = import_medicalnet()

        # MedicalNet ResNet-18.
        #
        # num_seg_classes is retained only because the
        # MedicalNet constructor requires the segmentation
        # head to exist internally.
        #
        # conv_seg is NOT used in the classification path.
        self.backbone = resnet18(
            sample_input_D=INPUT_D,
            sample_input_H=INPUT_H,
            sample_input_W=INPUT_W,
            num_seg_classes=1,
            shortcut_type="A",
            no_cuda=False,
        )

        # Load the verified official pretrained encoder.
        self._load_pretrained_encoder()

        # Classification pathway:
        #
        # layer4
        #   ->
        # AdaptiveAvgPool3d(1)
        #   ->
        # flatten
        #   ->
        # Linear(512, 1)
        #
        # conv_seg is deliberately excluded.
        self.global_pool = (
            nn.AdaptiveAvgPool3d(1)
        )

        self.classifier = nn.Linear(
            512,
            1,
        )

        if FREEZE_EARLY_LAYERS:
            self._freeze_early_layers()

    # -----------------------------------------------------------------
    # PRETRAINED WEIGHTS
    # -----------------------------------------------------------------

    def _load_pretrained_encoder(self):

        if not CHECKPOINT_PATH.exists():
            raise FileNotFoundError(
                "MedicalNet checkpoint not found:\n"
                f"{CHECKPOINT_PATH}"
            )

        checkpoint = torch.load(
            CHECKPOINT_PATH,
            map_location="cpu",
            weights_only=False,
        )

        if not isinstance(
            checkpoint,
            dict,
        ):
            raise RuntimeError(
                "MedicalNet checkpoint must be "
                "a dictionary."
            )

        if "state_dict" not in checkpoint:
            raise KeyError(
                "Expected checkpoint dictionary "
                "containing 'state_dict'."
            )

        pretrained_state = (
            checkpoint["state_dict"]
        )

        model_state = (
            self.backbone.state_dict()
        )

        compatible = {}

        for key, value in (
            pretrained_state.items()
        ):

            clean_key = str(key)

            if clean_key.startswith(
                "module."
            ):
                clean_key = (
                    clean_key[
                        len("module.") :
                    ]
                )

            # Segmentation head is not part
            # of the pretrained classification
            # encoder loading.
            if clean_key.startswith(
                "conv_seg"
            ):
                continue

            if clean_key not in model_state:
                continue

            expected_shape = tuple(
                model_state[
                    clean_key
                ].shape
            )

            checkpoint_shape = tuple(
                value.shape
            )

            if checkpoint_shape != expected_shape:
                raise RuntimeError(
                    "MedicalNet pretrained weight "
                    "shape mismatch:\n"
                    f"  key: {clean_key}\n"
                    f"  checkpoint: {checkpoint_shape}\n"
                    f"  model:      {expected_shape}"
                )

            compatible[
                clean_key
            ] = value

        # Determine which encoder parameters
        # are missing.
        missing_encoder = [
            key
            for key in model_state
            if not key.startswith(
                "conv_seg."
            )
            and key not in compatible
        ]

        if missing_encoder:
            raise RuntimeError(
                "Missing MedicalNet encoder weights:\n"
                + "\n".join(
                    missing_encoder
                )
            )

        result = (
            self.backbone.load_state_dict(
                compatible,
                strict=False,
            )
        )

        unexpected_non_seg = [
            key
            for key in result.missing_keys
            if not key.startswith(
                "conv_seg."
            )
        ]

        if unexpected_non_seg:
            raise RuntimeError(
                "Unexpected missing MedicalNet "
                "encoder keys after loading:\n"
                + "\n".join(
                    unexpected_non_seg
                )
            )

        unexpected_non_seg_keys = [
            key
            for key in result.unexpected_keys
            if not key.startswith(
                "conv_seg."
            )
        ]

        if unexpected_non_seg_keys:
            raise RuntimeError(
                "Unexpected non-segmentation keys "
                "after MedicalNet loading:\n"
                + "\n".join(
                    unexpected_non_seg_keys
                )
            )

        print(
            "MedicalNet pretrained tensors loaded: "
            f"{len(compatible)}"
        )

        print(
            "Missing encoder tensors: 0"
        )

        print(
            "Encoder shape mismatches: 0"
        )

    # -----------------------------------------------------------------
    # FREEZE EARLY LAYERS
    # -----------------------------------------------------------------

    def _freeze_early_layers(self):

        # Freeze convolution parameters.
        for param in (
            self.backbone
            .conv1
            .parameters()
        ):
            param.requires_grad = False

        # Freeze initial BatchNorm parameters.
        for param in (
            self.backbone
            .bn1
            .parameters()
        ):
            param.requires_grad = False

        # Freeze layer1 parameters.
        for param in (
            self.backbone
            .layer1
            .parameters()
        ):
            param.requires_grad = False

        # Freeze layer2 parameters.
        for param in (
            self.backbone
            .layer2
            .parameters()
        ):
            param.requires_grad = False

    # -----------------------------------------------------------------
    # TRAINING MODE
    # -----------------------------------------------------------------

    def train(self, mode: bool = True):

        """
        Keep the normal train/eval behavior, but ensure that
        frozen early layers remain in evaluation mode.

        This is important because the early MedicalNet layers
        contain BatchNorm layers. Setting requires_grad=False
        alone does NOT prevent BatchNorm running statistics from
        changing during model.train().

        Therefore:
            conv1  -> frozen
            layer1 -> frozen
            layer2 -> frozen

        and their BatchNorm running statistics remain fixed.

        Deeper trainable layers remain in training mode.
        """

        super().train(mode)

        if mode and FREEZE_EARLY_LAYERS:

            self.backbone.conv1.eval()
            self.backbone.bn1.eval()
            self.backbone.layer1.eval()
            self.backbone.layer2.eval()

        return self

    # -----------------------------------------------------------------
    # FORWARD
    # -----------------------------------------------------------------

    def forward(self, x):

        # Explicit MedicalNet encoder path.
        # conv_seg is never used.

        x = self.backbone.conv1(x)

        if hasattr(
            self.backbone,
            "bn1",
        ):
            x = self.backbone.bn1(x)

        x = self.backbone.relu(x)

        if hasattr(
            self.backbone,
            "maxpool",
        ):
            x = self.backbone.maxpool(x)

        x = self.backbone.layer1(x)

        x = self.backbone.layer2(x)

        x = self.backbone.layer3(x)

        x = self.backbone.layer4(x)

        x = self.global_pool(x)

        x = torch.flatten(
            x,
            1,
        )

        x = self.classifier(x)

        return x


# ---------------------------------------------------------------------
# MODEL INFORMATION
# ---------------------------------------------------------------------

def print_model_information(model):

    total_params = sum(
        p.numel()
        for p in model.parameters()
    )

    trainable_params = sum(
        p.numel()
        for p in model.parameters()
        if p.requires_grad
    )

    frozen_params = (
        total_params
        - trainable_params
    )

    print()
    print("=" * 70)
    print("MODEL INFORMATION")
    print("=" * 70)

    print(
        f"Total parameters:      "
        f"{total_params:,}"
    )

    print(
        f"Trainable parameters:  "
        f"{trainable_params:,}"
    )

    print(
        f"Frozen parameters:     "
        f"{frozen_params:,}"
    )

    print()
    print(
        "Trainable parameter groups:"
    )

    for name, param in (
        model.named_parameters()
    ):

        if param.requires_grad:
            print(
                f"  TRAINABLE: {name} "
                f"({param.numel():,})"
            )

    print()
    print(
        "Frozen parameter groups:"
    )

    for name, param in (
        model.named_parameters()
    ):

        if not param.requires_grad:
            print(
                f"  FROZEN:    {name} "
                f"({param.numel():,})"
            )

    print("=" * 70)


# ---------------------------------------------------------------------
# TRAINING
# ---------------------------------------------------------------------

def train_one_epoch(
    model,
    loader,
    optimizer,
    criterion,
):

    model.train()

    running_loss = 0.0
    n_samples = 0

    all_labels = []
    all_probs = []

    for (
        volumes,
        labels,
        _,
    ) in loader:

        volumes = volumes.to(
            DEVICE,
            non_blocking=True,
        )

        labels = labels.to(
            DEVICE,
            non_blocking=True,
        )

        optimizer.zero_grad(
            set_to_none=True
        )

        logits = model(
            volumes
        )

        loss = criterion(
            logits,
            labels,
        )

        loss.backward()

        optimizer.step()

        batch_size = (
            volumes.size(0)
        )

        running_loss += (
            loss.item()
            * batch_size
        )

        n_samples += batch_size

        probs = torch.sigmoid(
            logits
        )

        all_labels.extend(
            labels
            .detach()
            .cpu()
            .numpy()
            .reshape(-1)
            .tolist()
        )

        all_probs.extend(
            probs
            .detach()
            .cpu()
            .numpy()
            .reshape(-1)
            .tolist()
        )

    epoch_loss = (
        running_loss / n_samples
        if n_samples > 0
        else float("nan")
    )

    if len(
        set(all_labels)
    ) >= 2:

        epoch_auc = (
            roc_auc_score(
                all_labels,
                all_probs,
            )
        )

    else:

        epoch_auc = float("nan")

    return (
        epoch_loss,
        epoch_auc,
    )


# ---------------------------------------------------------------------
# VALIDATION
# ---------------------------------------------------------------------

@torch.no_grad()
def evaluate(
    model,
    loader,
    criterion,
):

    model.eval()

    running_loss = 0.0
    n_samples = 0

    all_labels = []
    all_probs = []

    for (
        volumes,
        labels,
        _,
    ) in loader:

        volumes = volumes.to(
            DEVICE,
            non_blocking=True,
        )

        labels = labels.to(
            DEVICE,
            non_blocking=True,
        )

        logits = model(
            volumes
        )

        loss = criterion(
            logits,
            labels,
        )

        batch_size = (
            volumes.size(0)
        )

        running_loss += (
            loss.item()
            * batch_size
        )

        n_samples += batch_size

        probs = torch.sigmoid(
            logits
        )

        all_labels.extend(
            labels
            .detach()
            .cpu()
            .numpy()
            .reshape(-1)
            .tolist()
        )

        all_probs.extend(
            probs
            .detach()
            .cpu()
            .numpy()
            .reshape(-1)
            .tolist()
        )

    epoch_loss = (
        running_loss / n_samples
        if n_samples > 0
        else float("nan")
    )

    if len(
        set(all_labels)
    ) >= 2:

        epoch_auc = (
            roc_auc_score(
                all_labels,
                all_probs,
            )
        )

    else:

        epoch_auc = float("nan")

    return (
        epoch_loss,
        epoch_auc,
        np.asarray(
            all_labels
        ),
        np.asarray(
            all_probs
        ),
    )


# ---------------------------------------------------------------------
# SINGLE TRAINING RUN
# ---------------------------------------------------------------------

def fit_model(
    train_df,
    val_df,
    seed,
    max_epochs,
):

    set_seed(seed)

    model = (
        MedicalNetFineTuneClassifier()
    )

    model = model.to(
        DEVICE
    )

    train_dataset = SMRIDataset(
        train_df
    )

    train_loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=0,
        pin_memory=(
            torch.cuda.is_available()
        ),
    )

    if len(val_df) > 0:

        val_dataset = SMRIDataset(
            val_df
        )

        val_loader = DataLoader(
            val_dataset,
            batch_size=BATCH_SIZE,
            shuffle=False,
            num_workers=0,
            pin_memory=(
                torch.cuda.is_available()
            ),
        )

    else:

        val_loader = None

    # Same unweighted BCE loss as Exp11.
    criterion = (
        nn.BCEWithLogitsLoss()
    )

    # Only trainable parameters are passed
    # to the optimizer.
    trainable_parameters = [
        p
        for p in model.parameters()
        if p.requires_grad
    ]

    if not trainable_parameters:
        raise RuntimeError(
            "No trainable parameters found."
        )

    optimizer = torch.optim.AdamW(
        trainable_parameters,
        lr=LEARNING_RATE,
        weight_decay=WEIGHT_DECAY,
    )

    scheduler = (
        torch.optim.lr_scheduler.ReduceLROnPlateau(
            optimizer,
            mode="max",
            factor=SCHEDULER_FACTOR,
            patience=SCHEDULER_PATIENCE,
        )
    )

    best_state = None
    best_epoch = 1
    best_val_auc = -np.inf

    epochs_without_improvement = 0

    history = []

    for epoch in range(
        1,
        max_epochs + 1,
    ):

        train_loss, train_auc = (
            train_one_epoch(
                model,
                train_loader,
                optimizer,
                criterion,
            )
        )

        if val_loader is not None:

            (
                val_loss,
                val_auc,
                _,
                _,
            ) = evaluate(
                model,
                val_loader,
                criterion,
            )

            if np.isfinite(
                val_auc
            ):

                scheduler.step(
                    val_auc
                )

        else:

            val_loss = float("nan")
            val_auc = float("nan")

        current_lr = (
            optimizer
            .param_groups[0]["lr"]
        )

        history.append(
            {
                "epoch": epoch,
                "train_loss": train_loss,
                "train_auc": train_auc,
                "val_loss": val_loss,
                "val_auc": val_auc,
                "learning_rate": current_lr,
            }
        )

        print(
            f"    Epoch {epoch:02d} | "
            f"train_loss={train_loss:.6f} | "
            f"train_auc={train_auc:.6f} | "
            f"val_loss={val_loss:.6f} | "
            f"val_auc={val_auc:.6f} | "
            f"lr={current_lr:.2e}"
        )

        # Validation-based epoch selection.
        if (
            val_loader is not None
            and np.isfinite(val_auc)
            and val_auc > best_val_auc
        ):

            best_val_auc = (
                val_auc
            )

            best_epoch = epoch

            best_state = copy.deepcopy(
                model.state_dict()
            )

            epochs_without_improvement = 0

        else:

            epochs_without_improvement += 1

        # Same early-stopping patience as Exp11.
        if (
            val_loader is not None
            and epochs_without_improvement
            >= EARLY_STOPPING_PATIENCE
        ):

            print(
                f"    Early stopping at "
                f"epoch {epoch}"
            )

            break

    # Restore the best validation model
    # for inner-fold training.
    if best_state is not None:

        model.load_state_dict(
            best_state
        )

    return (
        model,
        best_epoch,
        best_val_auc,
        pd.DataFrame(history),
    )


# ---------------------------------------------------------------------
# PREPARE DATA
# ---------------------------------------------------------------------

def load_and_validate_manifest():

    if not MANIFEST_PATH.exists():
        raise FileNotFoundError(
            "Manifest not found:\n"
            f"{MANIFEST_PATH}"
        )

    manifest = pd.read_csv(
        MANIFEST_PATH
    )

    required_columns = {
        "subject_id",
        "label",
        "acquisition_source",
        "mni_volume",
    }

    missing = (
        required_columns
        - set(manifest.columns)
    )

    if missing:
        raise ValueError(
            "Manifest missing columns: "
            f"{sorted(missing)}"
        )

    manifest["subject_id"] = (
        manifest["subject_id"]
        .astype(str)
    )

    manifest["label"] = (
        manifest["label"]
        .astype(int)
    )

    # Exact RMS-only cohort.
    rms = manifest[
        manifest[
            "acquisition_source"
        ]
        .astype(str)
        .str.upper()
        .eq("RMS")
    ].copy()

    rms = rms[
        rms["label"].isin(
            [0, 1]
        )
    ].copy()

    rms = (
        rms
        .drop_duplicates(
            "subject_id"
        )
        .reset_index(drop=True)
    )

    # Strict cohort validation.
    if len(rms) != N_SUBJECTS:
        raise ValueError(
            f"Expected {N_SUBJECTS} RMS subjects, "
            f"found {len(rms)}"
        )

    class_counts = (
        rms["label"]
        .value_counts()
        .sort_index()
        .to_dict()
    )

    expected_counts = {
        0: N_CONTROLS,
        1: N_SCHIZOPHRENIA,
    }

    if class_counts != expected_counts:
        raise ValueError(
            f"Expected class counts "
            f"{expected_counts}, "
            f"found {class_counts}"
        )

    # Every subject must have an existing
    # CNN tensor.
    missing_images = []

    for subject_id in (
        rms["subject_id"]
    ):

        path = (
            IMAGE_ROOT
            / f"{subject_id}.npy"
        )

        if not path.exists():
            missing_images.append(
                subject_id
            )

    if missing_images:
        raise FileNotFoundError(
            "Missing CNN tensors:\n"
            + "\n".join(
                missing_images
            )
        )

    # Validate labels are binary.
    if not set(
        rms["label"].unique()
    ).issubset({0, 1}):

        raise ValueError(
            "RMS cohort contains "
            "non-binary labels."
        )

    print(
        f"RMS subjects: "
        f"{len(rms)}"
    )

    print(
        f"Controls: "
        f"{(rms['label'] == 0).sum()}"
    )

    print(
        f"Schizophrenia: "
        f"{(rms['label'] == 1).sum()}"
    )

    return rms


# ---------------------------------------------------------------------
# LOAD NESTED CV ASSIGNMENTS
# ---------------------------------------------------------------------

def load_assignments(
    rms_df,
):

    if not ASSIGNMENTS_PATH.exists():
        raise FileNotFoundError(
            "Nested CV assignments not found:\n"
            f"{ASSIGNMENTS_PATH}"
        )

    assignments = pd.read_csv(
        ASSIGNMENTS_PATH
    )

    required = {
        "subject_id",
        "label",
        "outer_fold",
        "inner_fold",
        "role",
    }

    missing = (
        required
        - set(assignments.columns)
    )

    if missing:
        raise ValueError(
            "Nested assignment file missing: "
            f"{sorted(missing)}"
        )

    assignments["subject_id"] = (
        assignments["subject_id"]
        .astype(str)
    )

    assignments["label"] = (
        assignments["label"]
        .astype(int)
    )

    # Only RMS subjects.
    rms_ids = set(
        rms_df["subject_id"]
    )

    assignments = assignments[
        assignments["subject_id"]
        .isin(rms_ids)
    ].copy()

    assignments = (
        assignments
        .reset_index(drop=True)
    )

    expected_rows = (
        len(rms_df)
        * N_OUTER_FOLDS
        * N_INNER_FOLDS
    )

    if len(assignments) != (
        expected_rows
    ):
        raise ValueError(
            f"Expected {expected_rows} "
            f"RMS assignment rows, "
            f"found {len(assignments)}"
        )

    # Verify that assignment labels agree
    # with the manifest.
    manifest_labels = dict(
        zip(
            rms_df[
                "subject_id"
            ],
            rms_df[
                "label"
            ],
        )
    )

    assignment_label_mismatch = []

    for _, row in (
        assignments.iterrows()
    ):

        subject_id = str(
            row["subject_id"]
        )

        assignment_label = int(
            row["label"]
        )

        manifest_label = int(
            manifest_labels[
                subject_id
            ]
        )

        if (
            assignment_label
            != manifest_label
        ):

            assignment_label_mismatch.append(
                subject_id
            )

    if assignment_label_mismatch:
        raise ValueError(
            "Assignment labels disagree "
            "with manifest labels for subjects:\n"
            + "\n".join(
                sorted(
                    set(
                        assignment_label_mismatch
                    )
                )
            )
        )

    # Verify expected roles.
    valid_roles = {
        "INNER_TRAIN",
        "INNER_VALIDATION",
        "OUTER_TEST",
    }

    actual_roles = set(
        assignments[
            "role"
        ].astype(str)
    )

    if not actual_roles.issubset(
        valid_roles
    ):
        raise ValueError(
            "Unexpected CV roles found: "
            f"{sorted(actual_roles - valid_roles)}"
        )

    # Each subject should occur once for
    # each outer/inner combination.
    duplicate_rows = (
        assignments
        .duplicated(
            subset=[
                "subject_id",
                "outer_fold",
                "inner_fold",
            ]
        )
        .sum()
    )

    if duplicate_rows != 0:
        raise ValueError(
            "Duplicate subject/outer_fold/"
            f"inner_fold assignment rows: "
            f"{duplicate_rows}"
        )

    print(
        f"Nested assignment rows: "
        f"{len(assignments)}"
    )

    return assignments


# ---------------------------------------------------------------------
# DATAFRAME HELPERS
# ---------------------------------------------------------------------

def subset_by_ids(
    df,
    ids,
):

    ids = set(
        str(x)
        for x in ids
    )

    result = df[
        df["subject_id"]
        .isin(ids)
    ].copy()

    return (
        result
        .reset_index(drop=True)
    )


# ---------------------------------------------------------------------
# OUTER EVALUATION
# ---------------------------------------------------------------------

def evaluate_outer_fold(
    model,
    outer_test_df,
):

    criterion = (
        nn.BCEWithLogitsLoss()
    )

    dataset = SMRIDataset(
        outer_test_df
    )

    loader = DataLoader(
        dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0,
        pin_memory=(
            torch.cuda.is_available()
        ),
    )

    (
        loss,
        auc,
        labels,
        probs,
    ) = evaluate(
        model,
        loader,
        criterion,
    )

    subject_ids = (
        outer_test_df[
            "subject_id"
        ]
        .astype(str)
        .tolist()
    )

    if len(subject_ids) != len(
        labels
    ):
        raise RuntimeError(
            "Outer prediction subject count "
            "does not match label count."
        )

    result = pd.DataFrame(
        {
            "subject_id": subject_ids,
            "label": labels.astype(
                int
            ),
            "probability": probs.astype(
                float
            ),
        }
    )

    return (
        loss,
        auc,
        result,
    )


# ---------------------------------------------------------------------
# MODEL SANITY CHECK
# ---------------------------------------------------------------------

def run_model_sanity_check():

    print()
    print("=" * 80)
    print("MODEL SANITY CHECK")
    print("=" * 80)

    model = (
        MedicalNetFineTuneClassifier()
    )

    model = model.to(
        DEVICE
    )

    print_model_information(
        model
    )

    # Verify frozen/trainable status.
    frozen_prefixes = (
        "backbone.conv1.",
        "backbone.layer1.",
        "backbone.layer2.",
    )

    trainable_prefixes = (
        "backbone.layer3.",
        "backbone.layer4.",
        "classifier.",
    )

    for name, param in (
        model.named_parameters()
    ):

        if name.startswith(
            frozen_prefixes
        ):

            if param.requires_grad:
                raise RuntimeError(
                    f"Expected frozen parameter "
                    f"but found trainable: {name}"
                )

        elif name.startswith(
            trainable_prefixes
        ):

            if not param.requires_grad:
                raise RuntimeError(
                    f"Expected trainable parameter "
                    f"but found frozen: {name}"
                )

    # Verify frozen BatchNorm modules
    # are actually in evaluation mode
    # after model.train().
    model.train()

    if model.backbone.conv1.training:
        raise RuntimeError(
            "Frozen conv1 is still in training mode."
        )

    if model.backbone.layer1.training:
        raise RuntimeError(
            "Frozen layer1 is still in training mode."
        )

    if model.backbone.layer2.training:
        raise RuntimeError(
            "Frozen layer2 is still in training mode."
        )

    if not model.backbone.layer3.training:
        raise RuntimeError(
            "Trainable layer3 is not in training mode."
        )

    if not model.backbone.layer4.training:
        raise RuntimeError(
            "Trainable layer4 is not in training mode."
        )

    # Forward-pass check.
    dummy = torch.randn(
        2,
        1,
        INPUT_D,
        INPUT_H,
        INPUT_W,
        device=DEVICE,
    )

    with torch.no_grad():

        dummy_logits = model(
            dummy
        )

        dummy_probs = torch.sigmoid(
            dummy_logits
        )

    expected_output_shape = (
        2,
        1,
    )

    if tuple(
        dummy_logits.shape
    ) != expected_output_shape:

        raise RuntimeError(
            "Unexpected model output shape: "
            f"{tuple(dummy_logits.shape)}; "
            f"expected {expected_output_shape}"
        )

    if not torch.isfinite(
        dummy_logits
    ).all():

        raise RuntimeError(
            "Model produced non-finite "
            "dummy logits."
        )

    if not torch.isfinite(
        dummy_probs
    ).all():

        raise RuntimeError(
            "Model produced non-finite "
            "dummy probabilities."
        )

    print(
        f"Dummy input shape:   "
        f"{tuple(dummy.shape)}"
    )

    print(
        f"Dummy output shape:  "
        f"{tuple(dummy_logits.shape)}"
    )

    print(
        f"Dummy probability:   "
        f"{dummy_probs.min().item():.6f} - "
        f"{dummy_probs.max().item():.6f}"
    )

    print()
    print(
        "Model sanity check: PASS"
    )

    del model
    del dummy
    del dummy_logits
    del dummy_probs

    if torch.cuda.is_available():
        torch.cuda.empty_cache()


# ---------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------

def main():

    warnings.filterwarnings(
        "ignore",
        category=FutureWarning,
    )

    set_seed(
        SEED
    )

    TRAIN_ROOT.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("=" * 80)
    print("EXPERIMENT 12")
    print("MEDICALNET CONTROLLED FINE-TUNING")
    print("=" * 80)

    print(
        f"Project root:       "
        f"{PROJECT_ROOT}"
    )

    print(
        f"Device:             "
        f"{DEVICE}"
    )

    print(
        f"Checkpoint:         "
        f"{CHECKPOINT_PATH}"
    )

    print(
        f"Batch size:         "
        f"{BATCH_SIZE}"
    )

    print(
        f"Max epochs:         "
        f"{MAX_EPOCHS}"
    )

    print(
        f"Learning rate:      "
        f"{LEARNING_RATE}"
    )

    print(
        f"Weight decay:       "
        f"{WEIGHT_DECAY}"
    )

    print(
        f"Early stop patience:"
        f" {EARLY_STOPPING_PATIENCE}"
    )

    print(
        f"Scheduler patience: "
        f"{SCHEDULER_PATIENCE}"
    )

    if torch.cuda.is_available():

        print(
            f"GPU:                "
            f"{torch.cuda.get_device_name(0)}"
        )

    else:

        print(
            "WARNING: CUDA unavailable; "
            "using CPU."
        )

    # ---------------------------------------------------------------
    # Validate required paths.
    # ---------------------------------------------------------------

    if not CHECKPOINT_PATH.exists():
        raise FileNotFoundError(
            "Missing MedicalNet checkpoint:\n"
            f"{CHECKPOINT_PATH}"
        )

    if not IMAGE_ROOT.exists():
        raise FileNotFoundError(
            "MRI tensor directory not found:\n"
            f"{IMAGE_ROOT}"
        )

    # ---------------------------------------------------------------
    # Load RMS cohort.
    # ---------------------------------------------------------------

    rms_df = (
        load_and_validate_manifest()
    )

    # ---------------------------------------------------------------
    # Load exact nested CV assignments.
    # ---------------------------------------------------------------

    assignments = (
        load_assignments(
            rms_df
        )
    )

    # ---------------------------------------------------------------
    # Save experiment configuration.
    # ---------------------------------------------------------------

    config = {
        "experiment": "Experiment 12",
        "description": (
            "MedicalNet ResNet-18 "
            "controlled fine-tuning"
        ),
        "comparison_baseline": (
            "Experiment 11"
        ),
        "seed": SEED,
        "n_subjects": len(rms_df),
        "controls": int(
            (
                rms_df["label"] == 0
            ).sum()
        ),
        "schizophrenia": int(
            (
                rms_df["label"] == 1
            ).sum()
        ),
        "outer_folds": N_OUTER_FOLDS,
        "inner_folds": N_INNER_FOLDS,
        "batch_size": BATCH_SIZE,
        "max_epochs": MAX_EPOCHS,
        "early_stopping_patience": (
            EARLY_STOPPING_PATIENCE
        ),
        "learning_rate": LEARNING_RATE,
        "weight_decay": WEIGHT_DECAY,
        "scheduler": (
            "ReduceLROnPlateau"
        ),
        "scheduler_mode": "max",
        "scheduler_factor": (
            SCHEDULER_FACTOR
        ),
        "scheduler_patience": (
            SCHEDULER_PATIENCE
        ),
        "loss": (
            "BCEWithLogitsLoss"
        ),
        "optimizer": "AdamW",
        "frozen_layers": [
            "conv1",
            "layer1",
            "layer2",
        ],
        "trainable_layers": [
            "layer3",
            "layer4",
            "classifier",
        ],
        "frozen_batchnorm_statistics": True,
        "checkpoint": str(
            CHECKPOINT_PATH
        ),
        "image_shape": list(
            EXPECTED_IMAGE_SHAPE
        ),
        "cv_assignments": str(
            ASSIGNMENTS_PATH
        ),
        "outer_test_untouched": True,
        "oof_one_prediction_per_subject": True,
    }

    with open(
        TRAIN_ROOT
        / "experiment_config.json",
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            config,
            f,
            indent=2,
        )

    # ---------------------------------------------------------------
    # Model sanity check.
    # ---------------------------------------------------------------

    run_model_sanity_check()

    # ---------------------------------------------------------------
    # Nested CV.
    # ---------------------------------------------------------------

    outer_results = []
    inner_results = []
    oof_results = []

    for outer_fold in range(
        1,
        N_OUTER_FOLDS + 1,
    ):

        print()
        print("=" * 80)
        print(
            f"OUTER FOLD "
            f"{outer_fold}/{N_OUTER_FOLDS}"
        )
        print("=" * 80)

        outer_assignment = (
            assignments[
                assignments[
                    "outer_fold"
                ]
                == outer_fold
            ].copy()
        )

        # Outer test is identified solely from
        # OUTER_TEST rows.
        outer_test_ids = set(
            outer_assignment[
                outer_assignment[
                    "role"
                ]
                == "OUTER_TEST"
            ]["subject_id"]
            .astype(str)
        )

        outer_train_ids = (
            set(
                rms_df[
                    "subject_id"
                ].astype(str)
            )
            - outer_test_ids
        )

        if (
            outer_train_ids
            & outer_test_ids
        ):

            raise RuntimeError(
                "Outer train/test overlap detected."
            )

        outer_train_df = (
            subset_by_ids(
                rms_df,
                outer_train_ids,
            )
        )

        outer_test_df = (
            subset_by_ids(
                rms_df,
                outer_test_ids,
            )
        )

        print(
            f"Outer train: "
            f"{len(outer_train_df)}"
        )

        print(
            f"Outer test:  "
            f"{len(outer_test_df)}"
        )

        # -----------------------------------------------------------
        # Inner CV epoch selection.
        # -----------------------------------------------------------

        selected_epochs = []
        fold_inner_records = []

        for inner_fold in range(
            1,
            N_INNER_FOLDS + 1,
        ):

            print()
            print(
                f"  INNER FOLD "
                f"{inner_fold}/{N_INNER_FOLDS}"
            )

            inner_assignment = (
                outer_assignment[
                    outer_assignment[
                        "inner_fold"
                    ]
                    == inner_fold
                ]
            )

            inner_train_ids = set(
                inner_assignment[
                    inner_assignment[
                        "role"
                    ]
                    == "INNER_TRAIN"
                ]["subject_id"]
                .astype(str)
            )

            inner_val_ids = set(
                inner_assignment[
                    inner_assignment[
                        "role"
                    ]
                    == "INNER_VALIDATION"
                ]["subject_id"]
                .astype(str)
            )

            # Inner train and validation must be
            # disjoint.
            if (
                inner_train_ids
                & inner_val_ids
            ):

                raise RuntimeError(
                    f"Inner train/validation "
                    f"overlap detected in "
                    f"outer fold {outer_fold}, "
                    f"inner fold {inner_fold}."
                )

            # Neither inner set may contain
            # outer-test subjects.
            if (
                inner_train_ids
                & outer_test_ids
            ):

                raise RuntimeError(
                    f"Outer-test leakage into "
                    f"inner training detected "
                    f"in outer fold "
                    f"{outer_fold}, inner fold "
                    f"{inner_fold}."
                )

            if (
                inner_val_ids
                & outer_test_ids
            ):

                raise RuntimeError(
                    f"Outer-test leakage into "
                    f"inner validation detected "
                    f"in outer fold "
                    f"{outer_fold}, inner fold "
                    f"{inner_fold}."
                )

            inner_train_df = (
                subset_by_ids(
                    rms_df,
                    inner_train_ids,
                )
            )

            inner_val_df = (
                subset_by_ids(
                    rms_df,
                    inner_val_ids,
                )
            )

            print(
                f"    Inner train: "
                f"{len(inner_train_df)}"
            )

            print(
                f"    Inner validation: "
                f"{len(inner_val_df)}"
            )

            if len(
                inner_train_df
            ) == 0:

                raise RuntimeError(
                    "Inner training set is empty."
                )

            if len(
                inner_val_df
            ) == 0:

                raise RuntimeError(
                    "Inner validation set is empty."
                )

            # Deterministic but different seed
            # for each inner fold.
            seed = (
                SEED
                + outer_fold * 100
                + inner_fold
            )

            (
                model,
                best_epoch,
                best_val_auc,
                history,
            ) = fit_model(
                inner_train_df,
                inner_val_df,
                seed=seed,
                max_epochs=MAX_EPOCHS,
            )

            if not np.isfinite(
                best_val_auc
            ):

                raise RuntimeError(
                    f"Best validation AUC is "
                    f"not finite for outer "
                    f"fold {outer_fold}, "
                    f"inner fold {inner_fold}."
                )

            selected_epochs.append(
                int(best_epoch)
            )

            fold_inner_records.append(
                {
                    "outer_fold": outer_fold,
                    "inner_fold": inner_fold,
                    "best_epoch": int(
                        best_epoch
                    ),
                    "best_validation_auc": float(
                        best_val_auc
                    ),
                }
            )

            history_path = (
                TRAIN_ROOT
                / f"outer_fold_{outer_fold}"
                / f"inner_fold_{inner_fold}"
                / "history.csv"
            )

            history_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            history.to_csv(
                history_path,
                index=False,
            )

            # Free memory.
            del model

            if torch.cuda.is_available():
                torch.cuda.empty_cache()

        # -----------------------------------------------------------
        # Robust epoch selection.
        # Median of four inner-fold best epochs.
        # -----------------------------------------------------------

        selected_epoch = int(
            np.median(
                selected_epochs
            )
        )

        if selected_epoch < 1:
            raise RuntimeError(
                "Invalid selected epoch."
            )

        if selected_epoch > MAX_EPOCHS:
            raise RuntimeError(
                "Selected epoch exceeds "
                "MAX_EPOCHS."
            )

        print()
        print(
            f"  Inner selected epochs: "
            f"{selected_epochs}"
        )

        print(
            f"  Median selected epoch: "
            f"{selected_epoch}"
        )

        inner_results.extend(
            fold_inner_records
        )

        # -----------------------------------------------------------
        # Final outer model.
        #
        # Train on the COMPLETE outer-training
        # set only.
        #
        # The outer test set is never passed to
        # fit_model().
        #
        # No validation set is used here because
        # the epoch count has already been
        # selected inside inner CV.
        # -----------------------------------------------------------

        print()
        print(
            "  Training final outer model..."
        )

        (
            outer_model,
            _,
            _,
            outer_history,
        ) = fit_model(
            outer_train_df,
            pd.DataFrame(
                columns=rms_df.columns
            ),
            seed=SEED + outer_fold,
            max_epochs=selected_epoch,
        )

        outer_history_path = (
            TRAIN_ROOT
            / f"outer_fold_{outer_fold}"
            / "outer_training_history.csv"
        )

        outer_history.to_csv(
            outer_history_path,
            index=False,
        )

        # -----------------------------------------------------------
        # Evaluate ONLY on outer test.
        # -----------------------------------------------------------

        (
            outer_test_loss,
            outer_auc,
            outer_predictions,
        ) = evaluate_outer_fold(
            outer_model,
            outer_test_df,
        )

        if not np.isfinite(
            outer_auc
        ):

            raise RuntimeError(
                f"Outer fold {outer_fold} "
                "produced non-finite AUC."
            )

        print()
        print(
            f"  OUTER TEST AUC: "
            f"{outer_auc:.6f}"
        )

        print(
            f"  OUTER TEST LOSS: "
            f"{outer_test_loss:.6f}"
        )

        outer_results.append(
            {
                "outer_fold": outer_fold,
                "outer_train_size": len(
                    outer_train_df
                ),
                "outer_test_size": len(
                    outer_test_df
                ),
                "selected_epoch": (
                    selected_epoch
                ),
                "inner_epochs": ",".join(
                    str(x)
                    for x in selected_epochs
                ),
                "outer_auc": float(
                    outer_auc
                ),
                "outer_loss": float(
                    outer_test_loss
                ),
            }
        )

        outer_predictions[
            "outer_fold"
        ] = outer_fold

        outer_predictions[
            "selected_epoch"
        ] = selected_epoch

        oof_results.append(
            outer_predictions
        )

        # Save fold predictions.
        fold_prediction_path = (
            TRAIN_ROOT
            / f"outer_fold_{outer_fold}"
            / "outer_test_predictions.csv"
        )

        outer_predictions.to_csv(
            fold_prediction_path,
            index=False,
        )

        del outer_model

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    # -----------------------------------------------------------------
    # FINAL OOF RESULTS
    # -----------------------------------------------------------------

    outer_df = pd.DataFrame(
        outer_results
    )

    inner_df = pd.DataFrame(
        inner_results
    )

    oof_df = pd.concat(
        oof_results,
        ignore_index=True,
    )

    # ---------------------------------------------------------------
    # Outer-fold checks.
    # ---------------------------------------------------------------

    if len(
        outer_df
    ) != N_OUTER_FOLDS:

        raise RuntimeError(
            f"Expected {N_OUTER_FOLDS} "
            f"outer-fold results, "
            f"found {len(outer_df)}"
        )

    outer_auc_values = (
        outer_df[
            "outer_auc"
        ]
        .astype(float)
        .to_numpy()
    )

    if not np.isfinite(
        outer_auc_values
    ).all():

        raise RuntimeError(
            "Non-finite outer-fold AUC detected."
        )

    mean_fold_auc = float(
        np.mean(
            outer_auc_values
        )
    )

    fold_auc_sd = float(
        np.std(
            outer_auc_values,
            ddof=0,
        )
    )

    # -----------------------------------------------------------------
    # OOF INTEGRITY
    # -----------------------------------------------------------------

    if len(oof_df) != len(
        rms_df
    ):

        raise RuntimeError(
            f"Expected {len(rms_df)} OOF rows, "
            f"found {len(oof_df)}"
        )

    duplicate_count = int(
        oof_df[
            "subject_id"
        ]
        .duplicated()
        .sum()
    )

    if duplicate_count != 0:

        raise RuntimeError(
            f"OOF duplicate subjects: "
            f"{duplicate_count}"
        )

    unique_oof = (
        oof_df[
            "subject_id"
        ]
        .nunique()
    )

    if unique_oof != len(
        rms_df
    ):

        raise RuntimeError(
            f"Expected {len(rms_df)} "
            f"unique OOF subjects, "
            f"found {unique_oof}"
        )

    # Every expected subject must appear
    # exactly once.
    expected_ids = set(
        rms_df[
            "subject_id"
        ].astype(str)
    )

    actual_ids = set(
        oof_df[
            "subject_id"
        ].astype(str)
    )

    if expected_ids != actual_ids:

        missing = sorted(
            expected_ids
            - actual_ids
        )

        extra = sorted(
            actual_ids
            - expected_ids
        )

        raise RuntimeError(
            "OOF subject mismatch.\n"
            f"Missing: {missing}\n"
            f"Extra: {extra}"
        )

    # -----------------------------------------------------------------
    # OOF METRICS
    # -----------------------------------------------------------------

    y_true = (
        oof_df[
            "label"
        ]
        .astype(int)
        .to_numpy()
    )

    y_prob = (
        oof_df[
            "probability"
        ]
        .astype(float)
        .to_numpy()
    )

    if not np.isfinite(
        y_prob
    ).all():

        raise RuntimeError(
            "OOF probabilities contain "
            "non-finite values."
        )

    y_pred = (
        y_prob >= 0.5
    ).astype(int)

    oof_auc = float(
        roc_auc_score(
            y_true,
            y_prob,
        )
    )

    accuracy = float(
        accuracy_score(
            y_true,
            y_pred,
        )
    )

    balanced_accuracy = float(
        balanced_accuracy_score(
            y_true,
            y_pred,
        )
    )

    precision = float(
        precision_score(
            y_true,
            y_pred,
            zero_division=0,
        )
    )

    sensitivity = float(
        recall_score(
            y_true,
            y_pred,
            zero_division=0,
        )
    )

    specificity = float(
        recall_score(
            y_true,
            y_pred,
            pos_label=0,
            zero_division=0,
        )
    )

    f1 = float(
        f1_score(
            y_true,
            y_pred,
            zero_division=0,
        )
    )

    tn = int(
        (
            (y_true == 0)
            & (y_pred == 0)
        ).sum()
    )

    fp = int(
        (
            (y_true == 0)
            & (y_pred == 1)
        ).sum()
    )

    fn = int(
        (
            (y_true == 1)
            & (y_pred == 0)
        ).sum()
    )

    tp = int(
        (
            (y_true == 1)
            & (y_pred == 1)
        ).sum()
    )

    # -----------------------------------------------------------------
    # SAVE OUTPUTS
    # -----------------------------------------------------------------

    outer_df.to_csv(
        TRAIN_ROOT
        / "outer_fold_results.csv",
        index=False,
    )

    inner_df.to_csv(
        TRAIN_ROOT
        / "inner_fold_epoch_selection.csv",
        index=False,
    )

    oof_df.to_csv(
        TRAIN_ROOT
        / "oof_predictions.csv",
        index=False,
    )

    summary = {
        "experiment": "Experiment 12",
        "description": (
            "MedicalNet ResNet-18 "
            "controlled fine-tuning"
        ),
        "comparison_baseline": (
            "Experiment 11"
        ),
        "subjects": int(
            len(rms_df)
        ),
        "controls": int(
            (
                rms_df["label"] == 0
            ).sum()
        ),
        "schizophrenia": int(
            (
                rms_df["label"] == 1
            ).sum()
        ),
        "outer_auc_values": [
            float(x)
            for x in outer_auc_values
        ],
        "mean_fold_auc": (
            mean_fold_auc
        ),
        "fold_auc_population_sd": (
            fold_auc_sd
        ),
        "oof_roc_auc": oof_auc,
        "oof_accuracy": accuracy,
        "oof_balanced_accuracy": (
            balanced_accuracy
        ),
        "oof_precision": precision,
        "oof_sensitivity": sensitivity,
        "oof_specificity": specificity,
        "oof_f1": f1,
        "confusion_matrix": {
            "TN": tn,
            "FP": fp,
            "FN": fn,
            "TP": tp,
        },
        "oof_rows": int(
            len(oof_df)
        ),
        "oof_unique_subjects": int(
            unique_oof
        ),
        "oof_duplicate_subjects": (
            duplicate_count
        ),
        "oof_integrity": "PASS",
        "frozen_layers": [
            "conv1",
            "layer1",
            "layer2",
        ],
        "trainable_layers": [
            "layer3",
            "layer4",
            "classifier",
        ],
        "learning_rate": (
            LEARNING_RATE
        ),
        "early_stopping_patience": (
            EARLY_STOPPING_PATIENCE
        ),
        "weight_decay": (
            WEIGHT_DECAY
        ),
    }

    with open(
        TRAIN_ROOT
        / "final_summary.json",
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            summary,
            f,
            indent=2,
        )

    # -----------------------------------------------------------------
    # FINAL REPORT
    # -----------------------------------------------------------------

    report_lines = []

    report_lines.append(
        "=" * 80
    )

    report_lines.append(
        "EXPERIMENT 12 COMPLETE"
    )

    report_lines.append(
        "=" * 80
    )

    report_lines.append(
        f"RMS subjects: "
        f"{len(rms_df)}"
    )

    report_lines.append(
        "Class distribution: "
        f"Control="
        f"{int((rms_df['label'] == 0).sum())}, "
        f"Schizophrenia="
        f"{int((rms_df['label'] == 1).sum())}"
    )

    report_lines.append("")

    report_lines.append(
        "Controlled comparison against Experiment 11:"
    )

    report_lines.append(
        f"  Batch size: {BATCH_SIZE}"
    )

    report_lines.append(
        f"  Learning rate: {LEARNING_RATE}"
    )

    report_lines.append(
        f"  Weight decay: {WEIGHT_DECAY}"
    )

    report_lines.append(
        "  Loss: BCEWithLogitsLoss"
    )

    report_lines.append(
        "  Optimizer: AdamW"
    )

    report_lines.append(
        "  Scheduler: ReduceLROnPlateau"
    )

    report_lines.append(
        f"  Scheduler patience: "
        f"{SCHEDULER_PATIENCE}"
    )

    report_lines.append(
        f"  Early stopping patience: "
        f"{EARLY_STOPPING_PATIENCE}"
    )

    report_lines.append("")

    report_lines.append(
        "MedicalNet fine-tuning:"
    )

    report_lines.append(
        "  Frozen: conv1, layer1, layer2"
    )

    report_lines.append(
        "  Trainable: layer3, layer4, classifier"
    )

    report_lines.append(
        "  Frozen early BatchNorm statistics: YES"
    )

    report_lines.append("")

    report_lines.append(
        "Outer fold AUCs: "
        + str(
            [
                round(
                    x,
                    6,
                )
                for x in outer_auc_values
            ]
        )
    )

    report_lines.append(
        f"Mean fold AUC: "
        f"{mean_fold_auc:.6f}"
    )

    report_lines.append(
        f"Fold AUC population SD: "
        f"{fold_auc_sd:.6f}"
    )

    report_lines.append(
        f"OOF ROC-AUC: "
        f"{oof_auc:.6f}"
    )

    report_lines.append(
        f"OOF Accuracy: "
        f"{accuracy:.6f}"
    )

    report_lines.append(
        f"OOF Balanced Accuracy: "
        f"{balanced_accuracy:.6f}"
    )

    report_lines.append(
        f"OOF Precision: "
        f"{precision:.6f}"
    )

    report_lines.append(
        f"OOF Sensitivity: "
        f"{sensitivity:.6f}"
    )

    report_lines.append(
        f"OOF Specificity: "
        f"{specificity:.6f}"
    )

    report_lines.append(
        f"OOF F1: "
        f"{f1:.6f}"
    )

    report_lines.append("")

    report_lines.append(
        "Confusion Matrix:"
    )

    report_lines.append(
        f"  TN={tn}, FP={fp}, FN={fn}, TP={tp}"
    )

    report_lines.append("")

    report_lines.append(
        f"OOF rows: "
        f"{len(oof_df)}"
    )

    report_lines.append(
        f"OOF unique subjects: "
        f"{unique_oof}"
    )

    report_lines.append(
        f"OOF duplicate subjects: "
        f"{duplicate_count}"
    )

    report_lines.append(
        "OOF integrity: PASS"
    )

    report_lines.append("")

    report_lines.append(
        "Selected epochs by outer fold:"
    )

    report_lines.append(
        str(
            outer_df[
                [
                    "outer_fold",
                    "selected_epoch",
                    "inner_epochs",
                ]
            ].to_dict(
                orient="records"
            )
        )
    )

    report_lines.append(
        "=" * 80
    )

    with open(
        TRAIN_ROOT
        / "final_report.txt",
        "w",
        encoding="utf-8",
    ) as f:

        f.write(
            "\n".join(
                report_lines
            )
        )

    # -----------------------------------------------------------------
    # CONSOLE SUMMARY
    # -----------------------------------------------------------------

    print()
    print("=" * 80)
    print("EXPERIMENT 12 COMPLETE")
    print("=" * 80)

    print(
        f"Outer fold AUCs: "
        f"{[round(x, 6) for x in outer_auc_values]}"
    )

    print(
        f"Mean fold AUC: "
        f"{mean_fold_auc:.6f}"
    )

    print(
        f"Fold AUC population SD: "
        f"{fold_auc_sd:.6f}"
    )

    print(
        f"OOF ROC-AUC: "
        f"{oof_auc:.6f}"
    )

    print(
        f"OOF Accuracy: "
        f"{accuracy:.6f}"
    )

    print(
        f"OOF Balanced Accuracy: "
        f"{balanced_accuracy:.6f}"
    )

    print(
        f"OOF Precision: "
        f"{precision:.6f}"
    )

    print(
        f"OOF Sensitivity: "
        f"{sensitivity:.6f}"
    )

    print(
        f"OOF Specificity: "
        f"{specificity:.6f}"
    )

    print(
        f"OOF F1: "
        f"{f1:.6f}"
    )

    print(
        f"OOF rows: "
        f"{len(oof_df)}"
    )

    print(
        f"OOF unique subjects: "
        f"{unique_oof}"
    )

    print(
        f"OOF duplicate subjects: "
        f"{duplicate_count}"
    )

    print(
        "OOF integrity: PASS"
    )

    print()
    print(
        f"Results saved to:\n"
        f"{TRAIN_ROOT}"
    )

    print("=" * 80)


# ---------------------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------------------

if __name__ == "__main__":
    main()

