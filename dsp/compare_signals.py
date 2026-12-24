# Compare signal function (same idea as the test functions of the previous tasks)

def ReadSignalFile(file_name):
    expected_indices = []
    expected_samples = []
    with open(file_name, 'r') as f:
        line = f.readline()
        line = f.readline()
        line = f.readline()
        line = f.readline()
        while line:
            L = line.strip()
            if len(L.split()) == 2:
                L = L.split()
                expected_indices.append(int(L[0]))
                expected_samples.append(float(L[1]))
                line = f.readline()
            else:
                break
    return expected_indices, expected_samples


def CompareSignals(file_name, Your_indices, Your_samples, test_name="Test"):
    """Returns (passed: bool, message: str) and also prints the message."""
    expected_indices, expected_samples = ReadSignalFile(file_name)

    if (len(expected_samples) != len(Your_samples)) or (len(expected_indices) != len(Your_indices)):
        msg = f"{test_name} failed, your signal have different length from the expected one"
        print(msg)
        return False, msg
    for i in range(len(Your_indices)):
        if Your_indices[i] != expected_indices[i]:
            msg = f"{test_name} failed, your signal have different indicies from the expected one"
            print(msg)
            return False, msg
    for i in range(len(expected_samples)):
        if abs(Your_samples[i] - expected_samples[i]) < 0.01:
            continue
        msg = f"{test_name} failed, your signal have different values from the expected one"
        print(msg)
        return False, msg

    msg = f"{test_name} passed successfully"
    print(msg)
    return True, msg
