"""Research reconstruction. The serialized state has no forward method."""
import numpy as np


def residual(mlp, frame, activation="silu", post=True):
    import torch
    import torch.nn.functional as f

    torch.set_num_threads(1)
    params = mlp["state_dict"]
    activate = {"relu": f.relu, "silu": f.silu, "gelu": f.gelu}[activation]

    def affine(x, prefix):
        return f.linear(x, params[prefix+".weight"], params[prefix+".bias"])

    def norm(x, prefix):
        return f.layer_norm(x, (mlp["hidden"],), params[prefix+".weight"], params[prefix+".bias"])

    with torch.inference_mode():
        x = torch.as_tensor(mlp["scaler"].transform(frame.to_numpy()), dtype=torch.float32)
        x = activate(norm(affine(x, "in_proj.0"), "in_proj.1"))
        for i in range(1, 4):
            prefix = f"b{i}.net."
            h = activate(norm(affine(x, prefix+"0"), prefix+"1"))
            x = x + norm(affine(h, prefix+"4"), prefix+"5")
            if post:
                x = activate(x)
        return affine(x, "head").flatten().numpy().astype(float)


def predict(b, frame):
    from threadpoolctl import threadpool_limits
    if list(frame.columns) != b["feature_cols"] or not np.isfinite(frame.values).all():
        raise ValueError("Invalid input schema")
    x = frame.to_numpy(dtype=np.float32)
    with threadpool_limits(limits=1):
        members = {name: model.predict(x) for name, model in b["tree_models"].items()}
        members["res_mlp"] = np.expm1(residual(b["res_mlp"], frame))
        stack = np.column_stack([members[k] for k in b["model_order"]])
        prediction = b["meta_ridge"].predict(stack).reshape(-1)
        pad = b["thresholds"]["conformal_pad_m3s"]
        low = np.maximum(0, b["q10_model"].predict(x) - pad)
        high = b["q90_model"].predict(x) + pad
    if not np.isfinite(np.column_stack((stack, prediction, low, high))).all() or (prediction < 0).any():
        raise ValueError("Model returned invalid discharge")
    return prediction, low, high, members
