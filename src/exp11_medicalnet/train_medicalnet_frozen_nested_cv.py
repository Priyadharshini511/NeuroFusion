import sys
import random
import warnings
from pathlib import Path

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

warnings.filterwarnings("ignore")


# ================================================================
# PATHS
# ================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_ROOT = (
    PROJECT_ROOT
    / "processed_data"
    / "smri"
    / "cnn_dataset"
)

MANIFEST_PATH = (
    PROCESSED_ROOT.parent
    / "dataset"
    / "smri_subject_manifest_labeled.csv"
)

NESTED_ASSIGNMENTS = (
    PROCESSED_ROOT
    / "experiments"
    / "exp06_rms_cnn_aal"
    / "cross_validation"
    / "nested_cv_assignments.csv"
)

IMAGE_ROOT = (
    PROCESSED_ROOT
    / "images"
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

OUTPUT_ROOT = (
    PROCESSED_ROOT
    / "experiments"
    / "exp11_medicalnet_frozen"
    / "training_nested_cv"
)

OUTPUT_ROOT.mkdir(
    parents=True,
    exist_ok=True,
)

sys.path.insert(
    0,
    str(MEDICALNET_ROOT),
)

from models.resnet import resnet18


# ================================================================
# SETTINGS
# ================================================================

SEED = 42

N_OUTER_FOLDS = 5
N_INNER_FOLDS = 4

BATCH_SIZE = 2
MAX_EPOCHS = 30

LEARNING_RATE = 1e-3
WEIGHT_DECAY = 1e-4

EARLY_STOPPING_PATIENCE = 7

DEVICE = torch.device(
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)


# ================================================================
# REPRODUCIBILITY
# ================================================================

def set_seed(seed):
    seed = int(seed)

    random.seed(seed)
    np.random.seed(seed)

    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


set_seed(SEED)


# ================================================================
# DATASET
# ================================================================

class SMRIDataset(Dataset):

    def __init__(
        self,
        subject_ids,
        labels_by_subject,
        image_root,
    ):
        self.subject_ids = [
            str(x)
            for x in subject_ids
        ]

        self.labels_by_subject = labels_by_subject
        self.image_root = Path(image_root)

    def __len__(self):
        return len(self.subject_ids)

    def __getitem__(self, index):

        subject_id = self.subject_ids[index]

        image_path = (
            self.image_root
            / f"{subject_id}.npy"
        )

        if not image_path.exists():
            raise FileNotFoundError(
                f"MRI tensor not found:\n{image_path}"
            )

        volume = np.load(
            image_path
        )

        volume = torch.from_numpy(
           volume
        ).float()

        volume = volume.float()

        # Expected shape:
        # (1, 95, 117, 99)
        if tuple(volume.shape) != (
            1,
            95,
            117,
            99,
        ):
            raise ValueError(
                f"{subject_id}: unexpected tensor "
                f"shape {tuple(volume.shape)}"
            )

        label = torch.tensor(
            self.labels_by_subject[subject_id],
            dtype=torch.float32,
        )

        return (
            volume,
            label,
            subject_id,
        )


# ================================================================
# MEDICALNET CLASSIFIER
# ================================================================

class MedicalNetClassifier(nn.Module):

    def __init__(
        self,
        pretrained_checkpoint,
        freeze_encoder=True,
    ):
        super().__init__()

        self.backbone = resnet18(
            sample_input_D=95,
            sample_input_H=117,
            sample_input_W=99,
            num_seg_classes=2,
            shortcut_type="A",
            no_cuda=False,
        )

        checkpoint = torch.load(
            pretrained_checkpoint,
            map_location="cpu",
            weights_only=False,
        )

        if "state_dict" not in checkpoint:
            raise RuntimeError(
                "MedicalNet checkpoint does not "
                "contain 'state_dict'."
            )

        state_dict = checkpoint["state_dict"]

        clean_state_dict = {}

        for key, value in state_dict.items():

            if key.startswith("module."):
                key = key[len("module."):]

            clean_state_dict[key] = value

        model_state = self.backbone.state_dict()

        encoder_state = {
            key: value
            for key, value in clean_state_dict.items()
            if key in model_state
            and not key.startswith("conv_seg.")
        }

        missing_encoder = [
            key
            for key in model_state
            if key not in encoder_state
            and not key.startswith("conv_seg.")
        ]

        if missing_encoder:
            raise RuntimeError(
                "Missing MedicalNet encoder weights:\n"
                + "\n".join(
                    missing_encoder[:20]
                )
            )

        mismatches = []

        for key, value in encoder_state.items():

            if tuple(value.shape) != tuple(
                model_state[key].shape
            ):
                mismatches.append(
                    (
                        key,
                        tuple(value.shape),
                        tuple(model_state[key].shape),
                    )
                )

        if mismatches:
            raise RuntimeError(
                f"MedicalNet weight shape mismatches: "
                f"{mismatches[:10]}"
            )

        self.backbone.load_state_dict(
            encoder_state,
            strict=False,
        )

        self.pool = nn.AdaptiveAvgPool3d(1)

        self.classifier = nn.Linear(
            512,
            1,
        )

        if freeze_encoder:

            for parameter in self.backbone.parameters():
                parameter.requires_grad = False

        for parameter in self.classifier.parameters():
            parameter.requires_grad = True

    def forward(self, x):

        x = self.backbone.conv1(x)
        x = self.backbone.bn1(x)
        x = self.backbone.relu(x)
        x = self.backbone.maxpool(x)

        x = self.backbone.layer1(x)
        x = self.backbone.layer2(x)
        x = self.backbone.layer3(x)
        x = self.backbone.layer4(x)

        x = self.pool(x)

        x = torch.flatten(
            x,
            start_dim=1,
        )

        x = self.classifier(x)

        return x


# ================================================================
# LOAD MANIFEST
# ================================================================

print("=" * 70)
print("EXPERIMENT 11 — MEDICALNET 3D RESNET-18")
print("FROZEN ENCODER — LEAKAGE-SAFE 5×4 NESTED CV")
print("=" * 70)

print(
    f"Device: {DEVICE}"
)

if not torch.cuda.is_available():
    print(
        "WARNING: CUDA unavailable; using CPU."
    )
else:
    print(
        f"GPU: {torch.cuda.get_device_name(0)}"
    )

if not MANIFEST_PATH.exists():
    raise FileNotFoundError(
        f"Manifest not found:\n{MANIFEST_PATH}"
    )

if not NESTED_ASSIGNMENTS.exists():
    raise FileNotFoundError(
        f"Nested assignments not found:\n"
        f"{NESTED_ASSIGNMENTS}"
    )

if not CHECKPOINT_PATH.exists():
    raise FileNotFoundError(
        f"MedicalNet checkpoint not found:\n"
        f"{CHECKPOINT_PATH}"
    )

if not IMAGE_ROOT.exists():
    raise FileNotFoundError(
        f"MRI tensor directory not found:\n"
        f"{IMAGE_ROOT}"
    )


manifest = pd.read_csv(
    MANIFEST_PATH
)

manifest["subject_id"] = (
    manifest["subject_id"]
    .astype(str)
)

# RMS-only cohort.
manifest = manifest[
    manifest["acquisition_source"]
    .astype(str)
    .str.upper()
    == "RMS"
].copy()

manifest = manifest.sort_values(
    "subject_id"
).reset_index(drop=True)


# ================================================================
# COHORT VALIDATION
# ================================================================

if len(manifest) != 119:
    raise ValueError(
        f"Expected 119 RMS subjects, "
        f"found {len(manifest)}"
    )

if manifest["subject_id"].duplicated().any():
    raise ValueError(
        "Duplicate subjects detected."
    )

label_counts = (
    manifest["label"]
    .value_counts()
    .to_dict()
)

if int(label_counts.get(0, 0)) != 40:
    raise ValueError(
        f"Expected 40 controls, "
        f"found {label_counts.get(0, 0)}"
    )

if int(label_counts.get(1, 0)) != 79:
    raise ValueError(
        f"Expected 79 schizophrenia subjects, "
        f"found {label_counts.get(1, 0)}"
    )

print(
    f"RMS subjects: {len(manifest)}"
)

print(
    f"Controls: {label_counts.get(0, 0)}"
)

print(
    f"Schizophrenia: {label_counts.get(1, 0)}"
)


# ================================================================
# LOAD NESTED ASSIGNMENTS
# ================================================================

assignments = pd.read_csv(
    NESTED_ASSIGNMENTS
)

assignments["subject_id"] = (
    assignments["subject_id"]
    .astype(str)
)

manifest_subjects = set(
    manifest["subject_id"]
)

assignment_subjects = set(
    assignments["subject_id"].unique()
)

if manifest_subjects != assignment_subjects:
    raise ValueError(
        "Manifest and nested assignment "
        "subjects do not match."
    )


# ================================================================
# LABEL MAP
# ================================================================

labels_by_subject = dict(
    zip(
        manifest["subject_id"],
        manifest["label"].astype(int),
    )
)


# ================================================================
# TRAIN / VALIDATION FUNCTIONS
# ================================================================

def evaluate_model(
    model,
    loader,
):
    model.eval()

    probabilities = []
    labels = []
    subjects = []

    with torch.no_grad():

        for volumes, batch_labels, batch_subjects in loader:

            volumes = volumes.to(
                DEVICE,
                non_blocking=True,
            )

            logits = model(
                volumes
            )

            probs = torch.sigmoid(
                logits
            ).view(-1)

            probabilities.extend(
                probs.detach()
                .cpu()
                .numpy()
                .tolist()
            )

            labels.extend(
                batch_labels
                .numpy()
                .astype(int)
                .tolist()
            )

            subjects.extend(
                list(batch_subjects)
            )

    if len(set(labels)) < 2:
        auc = np.nan
    else:
        auc = roc_auc_score(
            labels,
            probabilities,
        )

    return (
        float(auc) if np.isfinite(auc)
        else np.nan,
        np.asarray(labels),
        np.asarray(probabilities),
        subjects,
    )


def train_one_model(
    model,
    train_ids,
    val_ids,
    selected_epochs=None,
):
    """
    Train frozen MedicalNet encoder.

    If selected_epochs is supplied, train for exactly
    that many epochs without using validation for
    early stopping.
    """

    train_dataset = SMRIDataset(
        train_ids,
        labels_by_subject,
        IMAGE_ROOT,
    )

    val_dataset = SMRIDataset(
        val_ids,
        labels_by_subject,
        IMAGE_ROOT,
    )

    train_loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=0,
        pin_memory=torch.cuda.is_available(),
    )

    val_loader = DataLoader(
        val_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0,
        pin_memory=torch.cuda.is_available(),
    )

    trainable_parameters = [
        parameter
        for parameter in model.parameters()
        if parameter.requires_grad
    ]

    optimizer = torch.optim.AdamW(
        trainable_parameters,
        lr=LEARNING_RATE,
        weight_decay=WEIGHT_DECAY,
    )

    criterion = nn.BCEWithLogitsLoss()

    best_auc = -np.inf
    best_state = None
    best_epoch = 1
    patience_counter = 0

    history = []

    if selected_epochs is not None:

        total_epochs = int(
            selected_epochs
        )

    else:

        total_epochs = MAX_EPOCHS

    for epoch in range(
        1,
        total_epochs + 1,
    ):

        model.train()

        # Encoder remains frozen.
        # Only classifier parameters receive gradients.

        running_loss = 0.0
        n_samples = 0

        for volumes, batch_labels, _ in train_loader:

            volumes = volumes.to(
                DEVICE,
                non_blocking=True,
            )

            batch_labels = batch_labels.to(
                DEVICE,
                non_blocking=True,
            ).view(-1, 1)

            optimizer.zero_grad(
                set_to_none=True
            )

            logits = model(
                volumes
            )

            loss = criterion(
                logits,
                batch_labels,
            )

            loss.backward()

            optimizer.step()

            batch_size = (
                batch_labels.shape[0]
            )

            running_loss += (
                loss.item()
                * batch_size
            )

            n_samples += batch_size

        train_loss = (
            running_loss / n_samples
        )

        val_auc, _, _, _ = evaluate_model(
            model,
            val_loader,
        )

        history.append(
            {
                "epoch": epoch,
                "train_loss": train_loss,
                "val_auc": val_auc,
            }
        )

        if selected_epochs is None:

            if (
                np.isfinite(val_auc)
                and val_auc > best_auc
            ):

                best_auc = val_auc
                best_epoch = epoch

                best_state = {
                    key: value.detach()
                    .cpu()
                    .clone()
                    for key, value
                    in model.state_dict().items()
                }

                patience_counter = 0

            else:

                patience_counter += 1

                if (
                    patience_counter
                    >= EARLY_STOPPING_PATIENCE
                ):
                    break

    if selected_epochs is None:

        if best_state is None:

            raise RuntimeError(
                "No valid best model found."
            )

        model.load_state_dict(
            best_state
        )

        return (
            model,
            best_epoch,
            history,
        )

    return (
        model,
        total_epochs,
        history,
    )


# ================================================================
# DETERMINE MEDIAN EPOCH USING INNER CV
# ================================================================

def determine_selected_epoch(
    outer_train_ids,
    outer_fold,
):
    """
    For each inner fold, train a fresh frozen MedicalNet
    model and select the epoch with the highest inner
    validation AUC.

    The median of the four selected epochs is then used
    for the final outer-training model.
    """

    selected_epochs = []
    inner_results = []

    outer_train_ids = set(
        str(x)
        for x in outer_train_ids
    )

    for inner_fold in range(
        1,
        N_INNER_FOLDS + 1,
    ):

        train_ids = assignments.loc[
            (
                assignments["outer_fold"]
                == outer_fold
            )
            & (
                assignments["inner_fold"]
                == inner_fold
            )
            & (
                assignments["role"]
                == "INNER_TRAIN"
            ),
            "subject_id",
        ].astype(str).tolist()

        val_ids = assignments.loc[
            (
                assignments["outer_fold"]
                == outer_fold
            )
            & (
                assignments["inner_fold"]
                == inner_fold
            )
            & (
                assignments["role"]
                == "INNER_VALIDATION"
            ),
            "subject_id",
        ].astype(str).tolist()

        if not set(train_ids).issubset(
            outer_train_ids
        ):
            raise RuntimeError(
                "Inner training subject outside "
                "outer training set."
            )

        if not set(val_ids).issubset(
            outer_train_ids
        ):
            raise RuntimeError(
                "Inner validation subject outside "
                "outer training set."
            )

        print(
            f"  Inner fold {inner_fold}/4"
        )

        model = MedicalNetClassifier(
            CHECKPOINT_PATH,
            freeze_encoder=True,
        ).to(DEVICE)

        (
            model,
            best_epoch,
            history,
        ) = train_one_model(
            model,
            train_ids,
            val_ids,
            selected_epochs=None,
        )

        selected_epochs.append(
            int(best_epoch)
        )

        best_history = [
            row
            for row in history
            if row["epoch"] == best_epoch
        ]

        best_auc = (
            best_history[0]["val_auc"]
            if best_history
            else np.nan
        )

        inner_results.append(
            {
                "outer_fold": outer_fold,
                "inner_fold": inner_fold,
                "best_epoch": int(best_epoch),
                "best_val_auc": float(best_auc)
                if np.isfinite(best_auc)
                else np.nan,
            }
        )

        del model

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    selected_epoch = int(
        round(
            np.median(
                selected_epochs
            )
        )
    )

    return (
        selected_epoch,
        selected_epochs,
        inner_results,
    )


# ================================================================
# OUTER NESTED CV
# ================================================================

oof_records = []
fold_results = []
all_inner_results = []

for outer_fold in range(
    1,
    N_OUTER_FOLDS + 1,
):

    print()
    print("=" * 70)
    print(
        f"OUTER FOLD "
        f"{outer_fold}/{N_OUTER_FOLDS}"
    )
    print("=" * 70)

    set_seed(
        SEED + outer_fold
    )

    outer_train_ids = assignments.loc[
        (
            assignments["outer_fold"]
            == outer_fold
        )
        & (
            assignments["role"]
            != "OUTER_TEST"
        ),
        "subject_id",
    ].astype(str).unique().tolist()

    outer_test_ids = assignments.loc[
        (
            assignments["outer_fold"]
            == outer_fold
        )
        & (
            assignments["role"]
            == "OUTER_TEST"
        ),
        "subject_id",
    ].astype(str).unique().tolist()

    if set(outer_train_ids) & set(
        outer_test_ids
    ):
        raise RuntimeError(
            "Outer train/test overlap detected."
        )

    print(
        f"Outer train subjects: "
        f"{len(outer_train_ids)}"
    )

    print(
        f"Outer test subjects: "
        f"{len(outer_test_ids)}"
    )

    # ------------------------------------------------------------
    # INNER EPOCH SELECTION
    # ------------------------------------------------------------

    print()
    print(
        "Determining epoch using inner CV..."
    )

    (
        selected_epoch,
        inner_epochs,
        inner_results,
    ) = determine_selected_epoch(
        outer_train_ids,
        outer_fold,
    )

    all_inner_results.extend(
        inner_results
    )

    print(
        f"Inner selected epochs: "
        f"{inner_epochs}"
    )

    print(
        f"Selected median epoch: "
        f"{selected_epoch}"
    )

    # ------------------------------------------------------------
    # FINAL OUTER-TRAIN MODEL
    # ------------------------------------------------------------

    model = MedicalNetClassifier(
        CHECKPOINT_PATH,
        freeze_encoder=True,
    ).to(DEVICE)

    (
        model,
        actual_epochs,
        _,
    ) = train_one_model(
        model,
        outer_train_ids,
        [],
        selected_epochs=selected_epoch,
    )

    # ------------------------------------------------------------
    # OUTER TEST EVALUATION
    # ------------------------------------------------------------

    outer_test_dataset = SMRIDataset(
        outer_test_ids,
        labels_by_subject,
        IMAGE_ROOT,
    )

    outer_test_loader = DataLoader(
        outer_test_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0,
        pin_memory=torch.cuda.is_available(),
    )

    (
        outer_auc,
        test_labels,
        test_probabilities,
        test_subjects,
    ) = evaluate_model(
        model,
        outer_test_loader,
    )

    print(
        f"Outer test AUC: "
        f"{outer_auc:.6f}"
    )

    # ------------------------------------------------------------
    # OOF RECORDS
    # ------------------------------------------------------------

    for sid, label, probability in zip(
        test_subjects,
        test_labels,
        test_probabilities,
    ):

        oof_records.append(
            {
                "subject_id": str(sid),
                "label": int(label),
                "probability": float(
                    probability
                ),
                "outer_fold": int(
                    outer_fold
                ),
            }
        )

    fold_results.append(
        {
            "outer_fold": int(
                outer_fold
            ),
            "outer_train_subjects": len(
                outer_train_ids
            ),
            "outer_test_subjects": len(
                outer_test_ids
            ),
            "inner_epochs": ",".join(
                map(
                    str,
                    inner_epochs,
                )
            ),
            "selected_epoch": int(
                selected_epoch
            ),
            "actual_epochs": int(
                actual_epochs
            ),
            "outer_auc": float(
                outer_auc
            ),
        }
    )

    del model

    if torch.cuda.is_available():
        torch.cuda.empty_cache()


# ================================================================
# OOF INTEGRITY
# ================================================================

oof_df = pd.DataFrame(
    oof_records
)

oof_path = (
    OUTPUT_ROOT
    / "oof_predictions.csv"
)

oof_df.to_csv(
    oof_path,
    index=False,
)

print()
print("=" * 70)
print("OOF INTEGRITY")
print("=" * 70)

oof_rows = len(oof_df)

unique_subjects = (
    oof_df["subject_id"]
    .nunique()
)

duplicate_subjects = (
    oof_df["subject_id"]
    .duplicated()
    .sum()
)

print(
    f"OOF rows: {oof_rows}"
)

print(
    f"Unique subjects: "
    f"{unique_subjects}"
)

print(
    f"Duplicate subjects: "
    f"{duplicate_subjects}"
)

if oof_rows != 119:
    raise RuntimeError(
        f"Expected 119 OOF rows, "
        f"found {oof_rows}"
    )

if unique_subjects != 119:
    raise RuntimeError(
        f"Expected 119 unique subjects, "
        f"found {unique_subjects}"
    )

if duplicate_subjects != 0:
    raise RuntimeError(
        "Duplicate OOF subjects detected."
    )

print(
    "OOF integrity: PASS"
)


# ================================================================
# FINAL METRICS
# ================================================================

oof_y = oof_df["label"].to_numpy(
    dtype=int
)

oof_prob = oof_df["probability"].to_numpy(
    dtype=float
)

oof_pred = (
    oof_prob >= 0.5
).astype(int)

outer_aucs = [
    row["outer_auc"]
    for row in fold_results
]

mean_fold_auc = float(
    np.mean(outer_aucs)
)

fold_auc_sd = float(
    np.std(
        outer_aucs,
        ddof=0,
    )
)

oof_auc = float(
    roc_auc_score(
        oof_y,
        oof_prob,
    )
)

accuracy = float(
    accuracy_score(
        oof_y,
        oof_pred,
    )
)

balanced_accuracy = float(
    balanced_accuracy_score(
        oof_y,
        oof_pred,
    )
)

precision = float(
    precision_score(
        oof_y,
        oof_pred,
        zero_division=0,
    )
)

sensitivity = float(
    recall_score(
        oof_y,
        oof_pred,
        zero_division=0,
    )
)

specificity = float(
    recall_score(
        1 - oof_y,
        1 - oof_pred,
        zero_division=0,
    )
)

f1 = float(
    f1_score(
        oof_y,
        oof_pred,
        zero_division=0,
    )
)


# ================================================================
# SAVE RESULTS
# ================================================================

pd.DataFrame(
    fold_results
).to_csv(
    OUTPUT_ROOT
    / "outer_fold_results.csv",
    index=False,
)

pd.DataFrame(
    all_inner_results
).to_csv(
    OUTPUT_ROOT
    / "inner_cv_results.csv",
    index=False,
)

summary = pd.DataFrame(
    [
        {
            "experiment":
                "EXP11_MEDICALNET_FROZEN",
            "cohort":
                "RMS_ONLY",
            "n_subjects":
                119,
            "controls":
                40,
            "schizophrenia":
                79,
            "architecture":
                "MedicalNet 3D ResNet-18",
            "pretrained":
                "resnet_18_23dataset.pth",
            "shortcut":
                "A",
            "encoder_frozen":
                True,
            "mean_fold_auc":
                mean_fold_auc,
            "fold_auc_population_sd":
                fold_auc_sd,
            "oof_roc_auc":
                oof_auc,
            "oof_accuracy":
                accuracy,
            "oof_balanced_accuracy":
                balanced_accuracy,
            "oof_precision":
                precision,
            "oof_sensitivity":
                sensitivity,
            "oof_specificity":
                specificity,
            "oof_f1":
                f1,
            "oof_rows":
                oof_rows,
            "unique_oof_subjects":
                unique_subjects,
            "duplicate_oof_subjects":
                duplicate_subjects,
            "integrity":
                "PASS",
        }
    ]
)

summary.to_csv(
    OUTPUT_ROOT
    / "experiment_summary.csv",
    index=False,
)


# ================================================================
# TEXT REPORT
# ================================================================

report_path = (
    OUTPUT_ROOT
    / "experiment_report.txt"
)

with open(
    report_path,
    "w",
    encoding="utf-8",
) as f:

    f.write(
        "EXPERIMENT 11 — MEDICALNET 3D RESNET-18\n"
    )
    f.write(
        "FROZEN ENCODER — LEAKAGE-SAFE 5×4 NESTED CV\n"
    )
    f.write("=" * 70 + "\n\n")

    f.write(
        "Cohort: RMS-only\n"
    )

    f.write(
        "Subjects: 119\n"
    )

    f.write(
        "Controls: 40\n"
    )

    f.write(
        "Schizophrenia: 79\n\n"
    )

    f.write(
        "Architecture: MedicalNet 3D ResNet-18\n"
    )

    f.write(
        "Shortcut: A\n"
    )

    f.write(
        "Pretrained checkpoint: "
        "resnet_18_23dataset.pth\n"
    )

    f.write(
        "Encoder frozen: True\n"
    )

    f.write(
        "Classification head: "
        "AdaptiveAvgPool3d + Linear(512,1)\n\n"
    )

    f.write(
        "Outer fold AUCs:\n"
    )

    for i, auc in enumerate(
        outer_aucs,
        start=1,
    ):

        f.write(
            f"Fold {i}: {auc:.6f}\n"
        )

    f.write("\n")

    f.write(
        f"Mean fold AUC: "
        f"{mean_fold_auc:.6f}\n"
    )

    f.write(
        f"Fold AUC population SD: "
        f"{fold_auc_sd:.6f}\n"
    )

    f.write(
        f"OOF ROC-AUC: "
        f"{oof_auc:.6f}\n"
    )

    f.write(
        f"OOF Accuracy: "
        f"{accuracy:.6f}\n"
    )

    f.write(
        f"OOF Balanced Accuracy: "
        f"{balanced_accuracy:.6f}\n"
    )

    f.write(
        f"OOF Precision: "
        f"{precision:.6f}\n"
    )

    f.write(
        f"OOF Sensitivity: "
        f"{sensitivity:.6f}\n"
    )

    f.write(
        f"OOF Specificity: "
        f"{specificity:.6f}\n"
    )

    f.write(
        f"OOF F1: "
        f"{f1:.6f}\n"
    )

    f.write("\n")

    f.write(
        f"OOF rows: {oof_rows}\n"
    )

    f.write(
        f"Unique OOF subjects: "
        f"{unique_subjects}\n"
    )

    f.write(
        f"Duplicate OOF subjects: "
        f"{duplicate_subjects}\n"
    )

    f.write(
        "OOF integrity: PASS\n"
    )


# ================================================================
# FINAL STATUS
# ================================================================

print()
print("=" * 70)
print("EXPERIMENT 11 COMPLETE")
print(
    f"Outer fold AUCs: "
    f"{[round(x, 6) for x in outer_aucs]}"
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
    f"OOF rows: {oof_rows}"
)
print(
    f"Unique OOF subjects: "
    f"{unique_subjects}"
)
print(
    f"Results: {OUTPUT_ROOT}"
)
print(
    "FINAL STATUS: "
    "EXPERIMENT 11 NESTED CV PASS"
)
print("=" * 70)