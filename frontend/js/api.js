// API client for backend communication

const API_BASE = '/api';

class API {
    /**
     * Get discussions with filters and pagination
     */
    static async getDiscussions(filters = {}, page = 1, perPage = 20) {
        const params = new URLSearchParams({
            page: page.toString(),
            per_page: perPage.toString(),
        });

        // Add filters
        if (filters.chat) params.append('chat', filters.chat);
        if (filters.dateFrom) params.append('date_from', filters.dateFrom);
        if (filters.dateTo) params.append('date_to', filters.dateTo);
        
        // Priority (can be multiple)
        if (filters.priority && filters.priority.length > 0) {
            filters.priority.forEach(p => params.append('priority', p));
        }

        // Complexity range
        if (filters.complexityMin) params.append('complexity_min', filters.complexityMin);
        if (filters.complexityMax) params.append('complexity_max', filters.complexityMax);

        // Value range
        if (filters.valueMin) params.append('value_min', filters.valueMin);
        if (filters.valueMax) params.append('value_max', filters.valueMax);

    // Text search
    if (filters.q) params.append('q', filters.q);

    // Sorting
        if (filters.sortBy) params.append('sort_by', filters.sortBy);
        if (filters.sortOrder) params.append('sort_order', filters.sortOrder);

        const response = await fetch(`${API_BASE}/discussions?${params}`);
        if (!response.ok) throw new Error('Failed to fetch discussions');
        return await response.json();
    }

    /**
     * Get single discussion details
     */
    static async getDiscussionDetail(discussionId) {
        const response = await fetch(`${API_BASE}/discussions/${discussionId}`);
        if (!response.ok) throw new Error('Discussion not found');
        return await response.json();
    }

    /**
     * Get statistics
     */
    static async getStats() {
        const response = await fetch(`${API_BASE}/stats`);
        if (!response.ok) throw new Error('Failed to fetch stats');
        return await response.json();
    }

    /**
     * Get list of available chats
     */
    static async getChats() {
        const response = await fetch(`${API_BASE}/chats`);
        if (!response.ok) throw new Error('Failed to fetch chats');
        return await response.json();
    }

    /**
     * Get list of available dates
     */
    static async getDates(chat = null) {
        const params = chat ? `?chat=${chat}` : '';
        const response = await fetch(`${API_BASE}/dates${params}`);
        if (!response.ok) throw new Error('Failed to fetch dates');
        return await response.json();
    }
}
