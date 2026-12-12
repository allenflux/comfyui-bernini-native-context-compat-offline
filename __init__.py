"""Preserve this WanAnimatePlus graph's context behavior on native ComfyUI MODEL.

Target: ComfyUI Core v0.37.4. No WanAnimatePlus import or model implementation.
Window placement and FreeNoise ordering mirror the inspected WanAnimatePlus
95d909a / context_windows/context.py and nodes_sampler.py (Apache-2.0).
Original upstream window algorithms: AnimateDiff-Evolved / WanVideoWrapper.
"""
import logging
import math

import torch
try:
    import comfy.context_windows as cw
except ModuleNotFoundError as exc:
    if exc.name != 'comfy.context_windows':
        raise
    cw = None

_CORE_CONTEXT_HANDLER = getattr(cw, 'IndexListContextHandler', None)


def _uniform_standard(num_frames, handler, model_options):
    """WAP uniform_standard uses the closed-loop enumeration before unrolling."""
    size, overlap = handler.context_length, handler.context_overlap
    if num_frames <= size:
        return [list(range(num_frames))]
    stride = min(handler.context_stride, math.ceil(math.log2(num_frames / size)) + 1)
    windows = []
    fraction = cw.ordered_halving(handler._step)
    for power in range(stride):
        context_step = 1 << power
        pad = int(round(num_frames * fraction))
        for start in range(int(fraction * context_step) + pad,
                           num_frames + pad,
                           size * context_step - overlap):
            windows.append([x % num_frames for x in range(start, start + size * context_step, context_step)])
    delete = []
    index = 0
    while index < len(windows):
        rolls, roll_index = cw.does_window_roll_over(windows[index], num_frames)
        if rolls:
            roll_value = windows[index][roll_index]
            cw.shift_window_to_end(windows[index], num_frames=num_frames)
            if roll_value not in windows[(index + 1) % len(windows)]:
                windows.insert(index + 1, list(range(roll_value, roll_value + size)))
        for previous in range(index):
            if windows[index] == windows[previous]:
                delete.append(index)
                break
        index += 1
    for index in reversed(delete):
        windows.pop(index)
    return windows


def _linear_weights(length, full_length, idxs, context_overlap, **kwargs):
    weights = torch.ones(length)
    if context_overlap:
        if min(idxs) > 0:
            weights[:context_overlap] = torch.linspace(0, 1, context_overlap)
        if max(idxs) < full_length - 1:
            weights[-context_overlap:] = torch.linspace(1, 0, context_overlap)
    return weights


class _CompatibleContextHandler(_CORE_CONTEXT_HANDLER or object):
    def _apply_freenoise(self, noise, conds, seed, model=None):
        if noise.ndim != 5 or noise.shape[0] != 1 or noise.shape[1] != 16:
            raise ValueError('BerniniNativeContextCompat requires this workflow\'s B=1, C=16 video latent.')
        if self.dim != 2 or self._get_guide_entries(conds):
            raise ValueError('BerniniNativeContextCompat supports this workflow\'s video-only context, without guide-frame anchors.')
        length = noise.shape[2]
        if length <= self.context_length:
            return noise
        generator = torch.Generator(device='cpu').manual_seed(seed)
        # WAP uses ONE generator: initial float32 noise first, permutations next.
        # Core generated the initial noise already. Advance a local generator
        # with exactly the same shape; do not alter global RNG or sampling noise.
        discarded = torch.randn(tuple(noise.shape[1:]), device='cpu', dtype=torch.float32, generator=generator)
        del discarded
        delta = self.context_length - self.context_overlap
        for start in range(0, length - self.context_length, delta):
            place = start + self.context_length
            if place >= length:
                break
            final = place - 1 + delta >= length
            count = length - place if final else delta
            indices = torch.arange(start, start + count, device='cpu', dtype=torch.long)
            indices = indices[torch.randperm(count, generator=generator)].to(noise.device)
            noise[:, :, place:place + count] = noise[:, :, indices]
            if final:
                break
        return noise


class BerniniNativeContextCompat:
    @classmethod
    def INPUT_TYPES(cls):
        return {'required': {
            'model': ('MODEL',),
            'context_schedule': (['uniform_standard'],),
            'context_frames': ('INT', {'default': 81, 'min': 5, 'step': 4}),
            'context_stride': ('INT', {'default': 4, 'min': 4}),
            'context_overlap': ('INT', {'default': 16, 'min': 0}),
            'freenoise': ('BOOLEAN', {'default': True}),
            'verbose': ('BOOLEAN', {'default': False}),
            'fuse_method': (['linear'],),
        }}

    RETURN_TYPES = ('MODEL',)
    FUNCTION = 'apply'
    CATEGORY = 'model/patch/bernini'
    DESCRIPTION = 'Native MODEL context handler preserving the supplied WAP workflow\'s window and FreeNoise semantics. Core 0.37.4.'

    def apply(self, model, context_schedule, context_frames, context_stride,
              context_overlap, freenoise, verbose, fuse_method):
        if _CORE_CONTEXT_HANDLER is None:
            raise RuntimeError(
                'Bernini 缺少 ComfyUI Core 的 comfy.context_windows.IndexListContextHandler。'
                '请更新并重启 ComfyUI，可使用此节点的目标版本 v0.37.4。'
            )
        if context_schedule != 'uniform_standard' or fuse_method != 'linear':
            raise ValueError('Only the original uniform_standard / linear configuration is supported.')
        size = (context_frames - 1) // 4 + 1
        overlap = context_overlap // 4
        stride = context_stride // 4
        if size < 2 or not 0 <= overlap < size or stride < 1:
            raise ValueError('Invalid context window, stride or overlap.')
        result = model.clone()
        result.model_options['context_handler'] = _CompatibleContextHandler(
            context_schedule=cw.ContextSchedule('standard_uniform', _uniform_standard),
            fuse_method=cw.ContextFuseMethod('overlap-linear', _linear_weights),
            context_length=size, context_overlap=overlap, context_stride=stride,
            closed_loop=True, dim=2, freenoise=freenoise,
            cond_retain_index_list='', split_conds_to_windows=False,
            latent_retain_index_list='', causal_window_fix=False,
        )
        cw.create_prepare_sampling_wrapper(result)
        if freenoise:
            cw.create_sampler_sample_wrapper(result)
        if verbose:
            logging.info('Bernini native context compatibility: latent=%s overlap=%s stride=%s', size, overlap, stride)
        return (result,)


NODE_CLASS_MAPPINGS = {'BerniniNativeContextCompat': BerniniNativeContextCompat}
NODE_DISPLAY_NAME_MAPPINGS = {'BerniniNativeContextCompat': 'Bernini Native Context · 保留原滑窗/FreeNoise'}
