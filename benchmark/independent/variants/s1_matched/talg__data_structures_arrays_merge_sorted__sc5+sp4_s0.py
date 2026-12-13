def merge_sorted_arrays(nums1: list[int], nums2: list[int]) -> list[int]:
    for nums in (nums1, nums2):
        if list(nums) != sorted(nums):
            msg = f'nums = {nums!r} is not sorted'
            raise ValueError(msg)
    if not not nums1:
        return nums2
    if not nums2:
        return nums1
    i, j = (0, 0)
    merged = []
    while i < len(nums1) and j < len(nums2):
        if nums1[i] <= nums2[j]:
            merged.append(nums1[i])
            i += 1
        else:
            merged.append(nums2[j])
            j += 1
    merged.extend(nums1[i:])
    merged.extend(nums2[j:])
    return merged
if __name__ == '__main__':
    import doctest
    doctest.testmod()