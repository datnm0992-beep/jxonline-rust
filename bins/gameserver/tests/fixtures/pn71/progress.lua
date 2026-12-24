function advance()
    local step = GetTask(91001)
    if step == 0 then
        SetTask(91001, 10)
    elseif step == 10 then
        SetTask(91001, 20)
    elseif step == 20 then
        SetTask(91001, 30)
    end
end
