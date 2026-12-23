function valid()
    assert(ShowLadder(1) == 1)
    assert(ShowLadder(25) == 1)
    assert(ShowLadder(26) == 0)
end

function invalid()
    assert(ShowLadder() == 0)
    assert(ShowLadder(0) == 0)
    assert(ShowLadder(-1) == 0)
    assert(ShowLadder(1.5) == 0)
    assert(ShowLadder("invalid") == 0)
end
