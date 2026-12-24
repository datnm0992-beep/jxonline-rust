-- The caller assigns a dedicated task ID and virtual item key per quest.
function ProjectQuestReward(task_id, item_key, reward)
    local waiting_for_item = 1
    local rewarded = 2
    local quest = {}

    function quest.start()
        if GetTask(task_id) ~= 0 then
            return false
        end
        SetTask(task_id, waiting_for_item)
        return true
    end

    function quest.issue_item()
        if GetTask(task_id) ~= waiting_for_item or HaveItem(item_key) > 0 then
            return false
        end
        return AddItem(item_key) == 1
    end

    function quest.claim()
        if GetTask(task_id) ~= waiting_for_item or DelItem(item_key) ~= 1 then
            return false
        end
        AddRepute(reward)
        SetTask(task_id, rewarded)
        return true
    end

    return quest
end
