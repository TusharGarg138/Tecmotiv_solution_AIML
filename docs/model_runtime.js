(function (global) {
  const FRIENDLY_FIELDS = {
    size_mb: "File size",
    hour_of_day: "Start hour",
    day_of_week: "Day of week",
    concurrent_jobs: "Active jobs for this tenant",
    queue_depth: "System queue depth",
    dest_latency_ms: "Destination latency",
    chunk_size_mb: "Transfer chunk size",
    quota_warning: "Quota warning",
    tenant_id: "Tenant",
    file_type: "File type",
    protocol: "Transfer protocol",
    source: "Submission source",
    region: "Destination region",
    queue_per_concurrency: "Queue depth per active job"
  };

  const DERIVED_GROUPS = {
    hour_sin: "hour_of_day",
    hour_cos: "hour_of_day",
    dow_sin: "day_of_week",
    dow_cos: "day_of_week",
    log_size_mb: "size_mb",
    latency_log: "dest_latency_ms"
  };

  function featureGroup(name) {
    let raw = name.replace(/^(cat|num)__/, "");
    raw = DERIVED_GROUPS[raw] || raw;
    for (const field of Object.keys(FRIENDLY_FIELDS).sort((a, b) => b.length - a.length)) {
      if (raw === field || raw.startsWith(`${field}_`)) return field;
    }
    return raw;
  }

  function numericValues(input) {
    const hour = Number(input.hour_of_day);
    const day = Number(input.day_of_week);
    const size = Math.max(0, Number(input.size_mb));
    const latency = Math.max(0, Number(input.dest_latency_ms));
    return {
      ...Object.fromEntries(
        ["size_mb", "hour_of_day", "day_of_week", "concurrent_jobs", "queue_depth", "dest_latency_ms", "chunk_size_mb"]
          .map((field) => [field, Number(input[field])])
      ),
      hour_sin: Math.sin(2 * Math.PI * hour / 24),
      hour_cos: Math.cos(2 * Math.PI * hour / 24),
      dow_sin: Math.sin(2 * Math.PI * day / 7),
      dow_cos: Math.cos(2 * Math.PI * day / 7),
      log_size_mb: Math.log1p(size),
      queue_per_concurrency: Number(input.queue_depth) / (Math.max(0, Number(input.concurrent_jobs)) + 1),
      latency_log: Math.log1p(latency)
    };
  }

  function transform(model, input) {
    const features = [];
    model.category_columns.forEach((column, index) => {
      const value = String(input[column]);
      model.categories[index].forEach((category) => features.push(String(category) === value ? 1 : 0));
    });
    const values = numericValues(input);
    model.numeric_columns.forEach((column, index) => {
      features.push(Math.fround((values[column] - model.numeric_means[index]) / model.numeric_scales[index]));
    });
    return features;
  }

  function treeValue(tree, features) {
    let node = tree;
    while (node.children) {
      const index = Number(node.split.slice(1));
      const value = features[index];
      const threshold = Math.fround(node.split_condition);
      const childId = Number.isFinite(value)
        ? (value < threshold ? node.yes : node.no)
        : node.missing;
      node = node.children.find((child) => child.nodeid === childId);
      if (!node) throw new Error("The browser model contains an invalid tree.");
    }
    return node.leaf;
  }

  function sigmoid(value) {
    if (value >= 0) return 1 / (1 + Math.exp(-value));
    const exponential = Math.exp(value);
    return exponential / (1 + exponential);
  }

  function isSupported(model, input) {
    for (const [field, supported] of Object.entries(model.supported_categories)) {
      if (!supported.some((value) => String(value) === String(input[field]))) return false;
    }
    for (const [field, [minimum, maximum]] of Object.entries(model.ranges)) {
      const value = Number(input[field]);
      if (!Number.isFinite(value) || value < minimum || value > maximum) return false;
    }
    return true;
  }

  function predict(model, input) {
    const features = transform(model, input);
    let margin = model.base_margin;
    for (const tree of model.trees) margin += treeValue(tree, features);

    const uncalibrated = sigmoid(margin);
    const pFail = sigmoid(-(model.calibration.a * uncalibrated + model.calibration.b));
    const supported = isSupported(model, input);
    const reasons = supported
      ? model.global_factors.map(
          (factor) => `${factor.name} is a leading overall model factor (${(factor.importance * 100).toFixed(1)}% of feature importance).`
        )
      : Array(3).fill("Input is outside training support; human review is required.");

    return {
      p_fail: pFail,
      decision: supported ? Number(pFail > model.decision_threshold) : -1,
      reasons,
      model_version: model.model_version
    };
  }

  global.IMDXModel = { predict };
})(globalThis);
