package com.service.impl;

import org.springframework.stereotype.Service;
import java.util.Map;
import java.util.List;

import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.mapper.EntityWrapper;
import com.baomidou.mybatisplus.plugins.Page;
import com.baomidou.mybatisplus.service.impl.ServiceImpl;
import com.utils.PageUtils;
import com.utils.Query;


import com.dao.TiyujianshenDao;
import com.entity.TiyujianshenEntity;
import com.service.TiyujianshenService;
import com.entity.vo.TiyujianshenVO;
import com.entity.view.TiyujianshenView;

@Service("tiyujianshenService")
public class TiyujianshenServiceImpl extends ServiceImpl<TiyujianshenDao, TiyujianshenEntity> implements TiyujianshenService {
	
	
    @Override
    public PageUtils queryPage(Map<String, Object> params) {
        Page<TiyujianshenEntity> page = this.selectPage(
                new Query<TiyujianshenEntity>(params).getPage(),
                new EntityWrapper<TiyujianshenEntity>()
        );
        return new PageUtils(page);
    }
    
    @Override
	public PageUtils queryPage(Map<String, Object> params, Wrapper<TiyujianshenEntity> wrapper) {
		  Page<TiyujianshenView> page =new Query<TiyujianshenView>(params).getPage();
	        page.setRecords(baseMapper.selectListView(page,wrapper));
	    	PageUtils pageUtil = new PageUtils(page);
	    	return pageUtil;
 	}

    
    @Override
	public List<TiyujianshenVO> selectListVO(Wrapper<TiyujianshenEntity> wrapper) {
 		return baseMapper.selectListVO(wrapper);
	}
	
	@Override
	public TiyujianshenVO selectVO(Wrapper<TiyujianshenEntity> wrapper) {
 		return baseMapper.selectVO(wrapper);
	}
	
	@Override
	public List<TiyujianshenView> selectListView(Wrapper<TiyujianshenEntity> wrapper) {
		return baseMapper.selectListView(wrapper);
	}

	@Override
	public TiyujianshenView selectView(Wrapper<TiyujianshenEntity> wrapper) {
		return baseMapper.selectView(wrapper);
	}


}
